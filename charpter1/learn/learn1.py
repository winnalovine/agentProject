import os

# 1. os.gettenv() 读环境变量
# 2.路径操作:os.path系列
# 跨平台路径拼接
logs_dir = os.path.join("project", "logs", "today.log")
# 取文件名或目录名
file_path ="/home/user/data.txt"
os.path.basename(file_path)
os.path.dirname(file_path)
# 检查文件/文件夹是否存在
if os.path.exists("config.yaml"):
    print("配置文件存在")
# 3.文件和目录操作
# 列出文件夹里所有文件
files = os.listdir("./data")
# 创建多级目录
os.makedirs("data/2026/08", exist_ok=True)
# 执行系统命令
os.system("echo Hello")
# os.system() 的缺点：它只是把命令扔给操作系统的 shell（如 CMD 或 Bash），
# 然后只返回状态码（0 或 1）。
# 你无法捕获命令执行的输出结果（比如返回的文本）。
# 而且它存在严重的安全风险
# （如果参数里有恶意命令，shell 会直接执行）。
# subprocess才是 Python 官方的“系统命令执行”标准库。
# 它能捕获输出结果，且更安全。

from openai import OpenAI
# 实例 类
client = OpenAI(
    api_key="xx",
    base_url="xxx"
) 
# 核心调用方式
response = client.chat.completions.create(
    model="",
    messages=[
        {"role":"system", "content": ""},
        {"role": "user", "content": ""}
    ],
    temperature=0.7, #越高越随机，越低越确定
    max_tokens=500, #最多生成多少个词
    stream=False  #false一次性返回
)
# 提取返回内容
response.choices[0].message.content
# 其他常用属性
response.usage.total_tokens
response.usage.prompt_tokens
response.usage.completion_tokens #输出消耗
response.choices[0].finish_reason # 模型为什么要结束，'stop'是正常结束
