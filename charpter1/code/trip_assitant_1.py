import os
from openai import OpenAI
from dotenv import load_dotenv
import requests
from tavily import TavilyClient

load_dotenv()

AGENT_SYSTEM_PROMPT = """
你是一个智能旅行助手。你的任务是分析用户的请求，并使用可用工具一步步地解决问题。

# 可用工具：
- `get_weather(city: str)`: 查询指定城市的实时天气。
- `get_attraction(city: str, weather: str)`: 根据城市和天气搜索推荐的旅游景点。weather参数必须从上一次的Observation中提取真实数据,不得伪造。

# 输出格式要求:
你的每次回复必须严格遵循以下格式,包含一对Thought和Action:
Thought: [你的思考过程和下一步计划]
Action: [你要执行的具体行动]

Action的格式必须是以下之一:
1.调用工具:function_name(arg_name="arg_value")
2.结束任务:Finish[最终答案]

# 重要规则:
- 每次只输出一对Thought-Action, 不要连续输出多对.
- Action必须在同一行, 不要换行.
- 当收集到足够信息可以回答用户问题时, 必须使用Action: Finish[最终答案]格式结束.

# 示例:
Thought: 用户询问北京天气,我需要调用工具
Action: get_weather(city="北京")
"""

def get_weather(city: str) -> str:
    url = f"https://wttr.in/{city}?format=j1"
    try:
        response = requests.get(url)
        response.raise_for_status()
        raw_data = response.json()
        temp_C = raw_data['current_condition'][0]['temp_C']
        weatherDesc = raw_data['current_condition'][0]['weatherDesc'][0]['value']
        return f"{city}当前天气: {weatherDesc},气温 {temp_C} 摄氏度"
    except requests.exceptions.RequestException as e:
    # 处理网络错误
        return f"错误:查询天气时遇到网络问题 - {e}"
    except (KeyError, IndexError) as e:
        # 处理数据解析错误
        return f"错误:解析天气数据失败，可能是城市名称无效 - {e}"



def get_attraction(city: str, weather: str) -> str:
    try:
        TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
        if not TAVILY_API_KEY:
            return "还未配置TAVILY_API_KEY"
        tavily = TavilyClient(api_key=TAVILY_API_KEY)
        research_prompt = f"{city}在{weather}天气下最值得去的旅游景点推荐及理由"
        response = tavily.search(query=research_prompt, search_depth="basic", include_answer=True)
        if response.get("answer"):
            return response.get("answer")
        formatted_results = []
        for result in response.get("results", []):
            formatted_results.append(f"-{result['title']}:{result['content']}")
        return "\n".join(formatted_results) if formatted_results else "没有找到相关景点."
    except Exception as e:
        print(f"查询推荐景点出错: {e}")



API_KEY = os.getenv("API_KEY")
BASE_URL = os.getenv("BASE_URL")
MODEL_ID = os.getenv("MODEL_ID")

class OpenAICompatibleClient:
    """
    一个用来调用任何兼容OpenAI接口的LLM服务的客户端
    """
    def __init__(self, model: str, api_key: str, base_url: str):
        self.model = model
        self.client = OpenAI(api_key=api_key, base_url=base_url)

    def generate(self, prompt: str, system_prompt: str = "你是一个乐于助人的助手。") -> str:
        """调用 LLM API 来生成回应。"""
        try:
            messages = [
                {"role": "system", "content": system_prompt}, 
                {"role": "user", "content": prompt}
            ]
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages, 
                stream=False
            )
            answer = response.choices[0].message.content
            return answer
        except Exception as e:
            print(f"调用LLM API时发生错误： {e}")
            return f"错误，调用语言模型服务时出错。{e}"

if __name__ == "__main__":
    # # 1. 实例化客户端
    # llm = OpenAICompatibleClient(
    #     model=MODEL_ID,
    #     api_key=API_KEY,
    #     base_url=BASE_URL
    # )
    
    # # 2. 准备消息
    # user_input = "北京天气怎么样?"
    
    # # 3. 调用并打印结果
    # print(f" 用户: {user_input}")
    # response = llm.generate(prompt=user_input, system_prompt=AGENT_SYSTEM_PROMPT)
    # print(f" 助手: {response}")

    print(get_weather("北京"))
    print(get_attraction("北京","晴"))