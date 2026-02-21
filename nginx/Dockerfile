FROM nginx:stable-alpine
ENV TLS_MODE off
ENV SITE_HOST localhost
RUN apk add --no-cache esh curl openssl
RUN curl https://get.acme.sh | sh
RUN rm -f /usr/local/bin/acme.sh && ln -s /root/.acme.sh/acme.sh /usr/local/bin/acme.sh
# RUN rm /etc/nginx/conf.d/default.conf
COPY nginx.conf.esh ssl_params backend_ssr_proxy json_logging /etc/nginx/
COPY nginx.conf /etc/nginx/
CMD ["/bin/sh", "-c", "echo $HTPASSWD > /etc/nginx/htpasswd && exec nginx -g 'daemon off;'"]
