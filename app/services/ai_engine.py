from app import db
from app.models import AIEngine
import requests
import json
import logging

# 配置日志
logger = logging.getLogger(__name__)

class AIEngineService:
    """AI引擎服务类，封装与第三方大模型的交互逻辑"""
    
    @staticmethod
    def get_all_engines():
        """获取所有AI引擎列表"""
        return AIEngine.query.all()
    
    @staticmethod
    def get_engine_by_id(engine_id):
        """根据ID获取AI引擎"""
        return AIEngine.query.get(engine_id)
    
    @staticmethod
    def create_engine(name, api_url, api_key, model_name, description=None, status=True):
        """创建新的AI引擎"""
        engine = AIEngine(
            name=name,
            api_url=api_url,
            api_key=api_key,
            model_name=model_name,
            description=description,
            status=status
        )
        db.session.add(engine)
        db.session.commit()
        return engine
    
    @staticmethod
    def update_engine(engine_id, **kwargs):
        """更新AI引擎信息"""
        engine = AIEngine.query.get(engine_id)
        if not engine:
            return None
        
        for key, value in kwargs.items():
            if hasattr(engine, key):
                setattr(engine, key, value)
        
        db.session.commit()
        return engine
    
    @staticmethod
    def delete_engine(engine_id):
        """删除AI引擎"""
        engine = AIEngine.query.get(engine_id)
        if not engine:
            return False
        
        db.session.delete(engine)
        db.session.commit()
        return True
    
    @staticmethod
    def call_engine(engine_id, messages, temperature=0.7, max_tokens=1000):
        """调用AI引擎生成回复
        
        Args:
            engine_id: AI引擎ID
            messages: 消息列表，格式为[{"role": "user", "content": "消息内容"}]
            temperature: 生成温度，控制回复的随机性
            max_tokens: 最大生成token数
            
        Returns:
            dict: 包含回复内容的字典
        """
        engine = AIEngine.query.get(engine_id)
        if not engine:
            return {"error": "AI引擎不存在"}
        
        if not engine.status:
            return {"error": "AI引擎已禁用"}
        
        try:
            # 构建请求数据，遵循OpenAI API格式
            payload = {
                "model": engine.model_name,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            
            # 发送请求
            headers = {
                "Authorization": f"Bearer {engine.api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                engine.api_url,
                headers=headers,
                data=json.dumps(payload)
            )
            
            # 解析响应
            if response.status_code == 200:
                result = response.json()
                return {
                    "success": True,
                    "content": result["choices"][0]["message"]["content"],
                    "model": engine.model_name,
                    "tokens_used": result["usage"]["total_tokens"]
                }
            else:
                return {
                    "success": False,
                    "error": f"API调用失败: {response.status_code}",
                    "details": response.text
                }
                
        except Exception as e:
            logger.error(f"调用AI引擎失败: {str(e)}")
            return {
                "success": False,
                "error": f"调用失败: {str(e)}"
            }
    
    @staticmethod
    def test_connection(engine_id):
        """测试与AI引擎的连接是否正常"""
        engine = AIEngine.query.get(engine_id)
        if not engine:
            return False, "AI引擎不存在"
        
        try:
            # 发送测试请求
            test_messages = [
                {"role": "system", "content": "你是一个AI助手"},
                {"role": "user", "content": "请返回'连接测试成功'"}
            ]
            
            result = AIEngineService.call_engine(engine_id, test_messages, max_tokens=10)
            
            if result.get("success") and "连接测试成功" in result.get("content", ""):
                return True, "连接测试成功"
            else:
                return False, result.get("error", "连接测试失败")
                
        except Exception as e:
            logger.error(f"测试AI引擎连接失败: {str(e)}")
            return False, f"连接测试失败: {str(e)}"
    
    @staticmethod
    def get_active_engines():
        """获取所有激活状态的AI引擎"""
        return AIEngine.query.filter_by(status=True).all()