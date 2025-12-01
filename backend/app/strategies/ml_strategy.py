"""
机器学习策略
使用机器学习模型预测股票走势
"""
import pandas as pd
import numpy as np
from typing import Dict, Any
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import pickle
import os

from .strategy_base import StrategyBase


class MLStrategy(StrategyBase):
    """
    机器学习策略
    使用随机森林模型预测未来走势
    """
    
    def __init__(self, params: Dict[str, Any]):
        super().__init__(params)
        self.model = None
        self.scaler = StandardScaler()
        self.look_back = params.get('look_back', 10)  # 回看期
        self.threshold = params.get('threshold', 0.6)  # 预测阈值
        self.model_path = params.get('model_path', 'ml_model.pkl')
        
        # 加载已训练的模型（如果存在）
        if os.path.exists(self.model_path):
            self.load_model()
        else:
            self.model = RandomForestClassifier(n_estimators=100, random_state=42)
    
    def prepare_features(self, data: pd.DataFrame, index: int) -> np.array:
        """
        准备特征
        
        Args:
            data: 历史数据
            index: 当前索引
            
        Returns:
            特征向量
        """
        if index < self.look_back:
            return None
        
        # 获取回看期数据
        history = data.iloc[index-self.look_back:index]
        
        # 计算技术指标作为特征
        features = []
        
        # 1. 价格相关特征
        features.append(history['close'].pct_change().mean())  # 平均收益率
        features.append(history['close'].pct_change().std())   # 收益率波动率
        features.append((history['close'].iloc[-1] - history['close'].iloc[0]) / history['close'].iloc[0])  # 区间收益
        
        # 2. 成交量特征
        features.append(history['volume'].mean())
        features.append(history['volume'].std())
        
        # 3. 均线特征
        ma5 = history['close'].rolling(5).mean().iloc[-1] if len(history) >= 5 else history['close'].mean()
        ma10 = history['close'].rolling(10).mean().iloc[-1] if len(history) >= 10 else history['close'].mean()
        features.append(ma5 / history['close'].iloc[-1] - 1)  # MA5偏离度
        features.append(ma10 / history['close'].iloc[-1] - 1)  # MA10偏离度
        
        # 4. 高低点特征
        features.append((history['high'].max() - history['close'].iloc[-1]) / history['close'].iloc[-1])
        features.append((history['close'].iloc[-1] - history['low'].min()) / history['close'].iloc[-1])
        
        # 5. 振幅特征
        features.append(((history['high'] - history['low']) / history['close']).mean())
        
        return np.array(features).reshape(1, -1)
    
    def train(self, data: pd.DataFrame):
        """
        训练模型
        
        Args:
            data: 训练数据
        """
        X = []
        y = []
        
        for i in range(self.look_back, len(data) - 1):
            features = self.prepare_features(data, i)
            if features is not None:
                X.append(features[0])
                # 标签：下一天涨为1，跌为0
                future_return = (data.iloc[i+1]['close'] - data.iloc[i]['close']) / data.iloc[i]['close']
                y.append(1 if future_return > 0 else 0)
        
        X = np.array(X)
        y = np.array(y)
        
        # 标准化特征
        X = self.scaler.fit_transform(X)
        
        # 训练模型
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        self.model.fit(X_train, y_train)
        
        # 输出准确率
        train_score = self.model.score(X_train, y_train)
        test_score = self.model.score(X_test, y_test)
        print(f"训练集准确率: {train_score:.2%}, 测试集准确率: {test_score:.2%}")
        
        # 保存模型
        self.save_model()
    
    def save_model(self):
        """保存模型"""
        with open(self.model_path, 'wb') as f:
            pickle.dump({
                'model': self.model,
                'scaler': self.scaler,
                'params': self.params
            }, f)
    
    def load_model(self):
        """加载模型"""
        with open(self.model_path, 'rb') as f:
            saved = pickle.load(f)
            self.model = saved['model']
            self.scaler = saved['scaler']
    
    def on_data(self, data: pd.DataFrame, index: int):
        """
        处理数据并生成交易信号
        
        Args:
            data: 历史数据
            index: 当前索引
        """
        # 准备特征
        features = self.prepare_features(data, index)
        if features is None:
            return
        
        # 标准化
        features_scaled = self.scaler.transform(features)
        
        # 预测
        prediction_proba = self.model.predict_proba(features_scaled)[0]
        up_probability = prediction_proba[1]  # 上涨概率
        
        current_price = data.iloc[index]['close']
        
        # 生成交易信号
        if not self.position:
            # 如果没有持仓，预测上涨概率大于阈值则买入
            if up_probability > self.threshold:
                self.buy(current_price, f"ML预测上涨概率: {up_probability:.2%}")
        else:
            # 如果有持仓，预测下跌概率大于阈值则卖出
            if up_probability < (1 - self.threshold):
                self.sell(current_price, f"ML预测下跌概率: {(1-up_probability):.2%}")
    
    @staticmethod
    def get_params_schema() -> Dict[str, Any]:
        """获取参数定义"""
        return {
            'look_back': {
                'type': 'int',
                'default': 10,
                'min': 5,
                'max': 30,
                'description': '特征回看期'
            },
            'threshold': {
                'type': 'float',
                'default': 0.6,
                'min': 0.5,
                'max': 0.9,
                'description': '预测概率阈值'
            }
        }
