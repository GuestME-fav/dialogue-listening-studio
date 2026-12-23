FROM debian:trixie-slim

COPY packages/*.deb /tmp/dls.deb
RUN apt-get update \
    && apt-get install -y --no-install-recommends /tmp/dls.deb dbus-x11 desktop-file-utils pulseaudio xauth xvfb \
    && rm -rf /var/lib/apt/lists/* /tmp/dls.deb \
    && useradd --create-home dls
USER dls
