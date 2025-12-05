import requests
import json
import logging
from urllib.parse import urljoin
from app.config.request_headers import browser_headers

# 配置日志
logger = logging.getLogger(__name__)

class APIClient:
    """通用API客户端类，封装HTTP请求的通用逻辑"""
    
    def __init__(self, base_url, api_key, timeout=30, use_browser_headers=False):
        """初始化API客户端
        
        Args:
            base_url: API基础URL
            api_key: API密钥
            timeout: 请求超时时间（秒）
            use_browser_headers: 是否使用浏览器模拟请求头
        """
        self.base_url = base_url
        self.api_key = api_key
        self.timeout = timeout
        
        # 设置默认请求头
        if use_browser_headers:
            # 使用浏览器模拟请求头
            self.headers = browser_headers.copy()
            # 如果提供了API密钥，添加认证头
            if api_key:
                self.headers["Authorization"] = f"Bearer {self.api_key}"
        else:
            # 默认API请求头
            self.headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
    
    def use_browser_headers(self):
        """切换到使用浏览器模拟请求头"""
        self.headers = browser_headers.copy()
        if self.api_key:
            self.headers["Authorization"] = f"Bearer {self.api_key}"
    
    def use_api_headers(self):
        """切换到使用默认API请求头"""
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def _request(self, method, endpoint, **kwargs):
        """发送HTTP请求
        
        Args:
            method: 请求方法（GET, POST, PUT, DELETE等）
            endpoint: API端点
            **kwargs: 其他请求参数
            
        Returns:
            dict: 响应数据
        """
        try:
            # 构建完整URL
            url = urljoin(self.base_url, endpoint)
            
            # 发送请求
            response = requests.request(
                method=method,
                url=url,
                headers=self.headers,
                timeout=self.timeout,
                **kwargs
            )
            
            # 检查响应状态
            response.raise_for_status()
            
            # 解析响应JSON
            return response.json()
            
        except requests.exceptions.Timeout:
            logger.error(f"API请求超时: {url}")
            raise Exception("API请求超时")
        except requests.exceptions.ConnectionError:
            logger.error(f"API连接错误: {url}")
            raise Exception("API连接错误")
        except requests.exceptions.HTTPError as e:
            logger.error(f"API请求失败 ({e.response.status_code}): {url} - {e.response.text}")
            raise Exception(f"API请求失败 ({e.response.status_code}): {e.response.text}")
        except json.JSONDecodeError:
            logger.error(f"API响应解析错误: {url}")
            raise Exception("API响应解析错误")
        except Exception as e:
            logger.error(f"API请求异常: {url} - {str(e)}")
            raise Exception(f"API请求异常: {str(e)}")
    
    def get(self, endpoint, **kwargs):
        """发送GET请求
        
        Args:
            endpoint: API端点
            **kwargs: 其他请求参数
            
        Returns:
            dict: 响应数据
        """
        return self._request("GET", endpoint, **kwargs)
    
    def post(self, endpoint, data=None, json=None, **kwargs):
        """发送POST请求
        
        Args:
            endpoint: API端点
            data: 请求数据（表单格式）
            json: 请求数据（JSON格式）
            **kwargs: 其他请求参数
            
        Returns:
            dict: 响应数据
        """
        return self._request("POST", endpoint, data=data, json=json, **kwargs)
    
    def put(self, endpoint, data=None, json=None, **kwargs):
        """发送PUT请求
        
        Args:
            endpoint: API端点
            data: 请求数据（表单格式）
            json: 请求数据（JSON格式）
            **kwargs: 其他请求参数
            
        Returns:
            dict: 响应数据
        """
        return self._request("PUT", endpoint, data=data, json=json, **kwargs)
    
    def delete(self, endpoint, **kwargs):
        """发送DELETE请求
        
        Args:
            endpoint: API端点
            **kwargs: 其他请求参数
            
        Returns:
            dict: 响应数据
        """
        return self._request("DELETE", endpoint, **kwargs)

class OpenAIAPIClient(APIClient):
    """OpenAI API客户端类，封装OpenAI API的特定逻辑"""
    
    def __init__(self, base_url, api_key, timeout=30):
        """初始化OpenAI API客户端
        
        Args:
            base_url: API基础URL
            api_key: API密钥
            timeout: 请求超时时间（秒）
        """
        super().__init__(base_url, api_key, timeout)
    
    def chat_completion(self, model, messages, temperature=0.7, max_tokens=1000, **kwargs):
        """调用聊天完成API
        
        Args:
            model: 模型名称
            messages: 消息列表，格式为[{"role": "user", "content": "消息内容"}]
            temperature: 生成温度，控制回复的随机性
            max_tokens: 最大生成token数
            **kwargs: 其他请求参数
            
        Returns:
            dict: 响应数据
        """
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            **kwargs
        }
        
        return self.post("/v1/chat/completions", json=payload)
    
    def text_completion(self, model, prompt, temperature=0.7, max_tokens=1000, **kwargs):
        """调用文本完成API
        
        Args:
            model: 模型名称
            prompt: 提示文本
            temperature: 生成温度，控制回复的随机性
            max_tokens: 最大生成token数
            **kwargs: 其他请求参数
            
        Returns:
            dict: 响应数据
        """
        payload = {
            "model": model,
            "prompt": prompt,
            "temperature": temperature,
            "max_tokens": max_tokens,
            **kwargs
        }
        
        return self.post("/v1/completions", json=payload)