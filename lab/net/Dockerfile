FROM python:3.13-alpine
RUN apk add --no-cache iproute2 iputils bind-tools nftables curl tcpdump procps lsof
RUN adduser -D -u 10002 app
COPY web.sh /usr/local/bin/web
RUN chmod 755 /usr/local/bin/web
CMD ["sleep", "infinity"]
