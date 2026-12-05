FROM python:3.12.8-slim
# FIXED: no secret in the image, no remote script, no unchecked ADD, non-root user
COPY . /srv/app
WORKDIR /srv/app
RUN pip install -r requirements.txt && useradd --system tallybridge
USER tallybridge
CMD ["python", "-m", "app.main"]
