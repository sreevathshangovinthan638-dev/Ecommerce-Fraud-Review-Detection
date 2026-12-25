FROM python:3.14-slim
ENV PUBLIC_DEMO=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 HOME=/home/demo
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && apt-get clean
RUN useradd -m -u 1000 demo && mkdir /home/demo/app && chown demo:demo /home/demo/app
WORKDIR /home/demo/app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=demo:demo . .
USER demo
RUN python build_models.py
EXPOSE 7860
CMD ["python","-m","streamlit","run","app.py","--server.address=0.0.0.0","--server.port=7860","--server.headless=true","--browser.gatherUsageStats=false","--server.maxUploadSize=1"]
