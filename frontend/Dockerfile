FROM nginxinc/nginx-unprivileged:1.27-alpine

#apk upgrade
USER root
RUN apk upgrade --no-cache
USER nginx
# Copiar configuración endurecida y archivos estáticos

COPY nginx.conf /etc/nginx/conf.d/default.conf

COPY index.html /usr/share/nginx/html/index.html



# La imagen base ya ejecuta con usuario no-root (nginx) en el puerto 8080

EXPOSE 8080



CMD ["nginx", "-g", "daemon off;"]



