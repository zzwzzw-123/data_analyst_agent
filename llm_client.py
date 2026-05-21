"""
LLM 客户端封装
支持 OpenAI API 调用
"""
import json
import requests
from typing import Dict, List, Optional, Any
from config import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL


class LLMClient:
    """LLM 客户端类"""
    
    def __init__(self, api_key: str = None, base_url: str = None, model: str = None):
        self.api_key = api_key or OPENAI_API_KEY
        self.base_url = base_url or OPENAI_BASE_URL
        self.model = model or OPENAI_MODEL
        
    def chat_completion(
        self, 
        messages: List[Dict[str, str]], 
        temperature: float = 0.3,
        max_tokens: int = 2000,
        tools: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """
        调用 LLM Chat Completion API
        
        Args:
            messages: 消息列表
            temperature: 温度参数
            max_tokens: 最大token数
            tools: 可选的工具定义
            
        Returns:
            API 响应结果
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        if tools:
            payload["tools"] = tools
            
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {
                "error": str(e),
                "choices": [{"message": {"content": f"API调用失败: {str(e)}"}}]
            }
    
    def generate_text(
        self, 
        prompt: str, 
        system_prompt: str = "",
        temperature: float = 0.3
    ) -> str:
        """
        简单的文本生成接口
        
        Args:
            prompt: 用户提示
            system_prompt: 系统提示
            temperature: 温度参数
            
        Returns:
            生成的文本
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        result = self.chat_completion(messages, temperature)
        
        if "error" in result and "choices" not in result:
            return f"生成失败: {result.get('error', '未知错误')}"
            
        return result["choices"][0]["message"]["content"]
    
    def generate_json(
        self, 
        prompt: str, 
        system_prompt: str = "",
        temperature: float = 0.2
    ) -> Dict[str, Any]:
        """
        生成 JSON 格式的输出
        
        Args:
            prompt: 用户提示
            system_prompt: 系统提示
            temperature: 温度参数
            
        Returns:
            解析后的 JSON 对象
        """
        system = system_prompt + "\n请以JSON格式返回结果，不要包含markdown代码块标记。"
        text = self.generate_text(prompt, system, temperature)
        
        # 清理可能的 markdown 代码块
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
        
        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            return {
                "error": f"JSON解析失败: {str(e)}",
                "raw_text": text
            }


# 全局 LLM 客户端实例
llm_client = LLMClient()
