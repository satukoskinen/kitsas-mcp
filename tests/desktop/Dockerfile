FROM debian:trixie-slim
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends build-essential qt6-base-dev qt6-base-dev-tools qt6-svg-dev qt6-pdf-dev qt6-webengine-dev qt6-5compat-dev libqt6sql6-sqlite qt6-qpa-plugins libzip-dev xvfb xdotool xauth fonts-dejavu-core python3 openbox && rm -rf /var/lib/apt/lists/*
WORKDIR /src
COPY kitsas kitsas
ENV LANG=C.UTF-8
RUN mkdir /build && cd /build && qmake6 /src/kitsas/kitsas.pro 'QMAKE_CXXFLAGS_RELEASE=-O0' && make -s -j4
USER 10001:10001
ENV HOME=/tmp/user
WORKDIR /tmp
