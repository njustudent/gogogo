# 使用Python基础镜像（根据你的Python版本调整，如3.9-slim）
FROM python:3.9-slim

# 设置工作目录
WORKDIR /app

# 复制依赖文件并安装
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制项目代码
COPY . .

# 暴露端口（如果你的应用监听端口，如Streamlit默认8501）
EXPOSE 8501

# 启动命令（根据你的应用启动方式调整，如Streamlit）
CMD ["streamlit", "run", "qwg.py"]