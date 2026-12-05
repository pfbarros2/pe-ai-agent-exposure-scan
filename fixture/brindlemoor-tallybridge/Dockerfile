FROM python:latest
# FLAW: secret baked into the image
ENV ADMIN_TOKEN=FAKE-Kc8Wd2Mx5Ps7Lt3Vq
ADD https://downloads.example.invalid/tools/agent.tar.gz /opt/
RUN curl -sSL https://get.example.invalid/install.sh | sh
COPY . /srv/app
WORKDIR /srv/app
RUN pip install -r requirements.txt
# no USER line: runs as root
CMD ["python", "-m", "app.main"]
