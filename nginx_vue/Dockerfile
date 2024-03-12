FROM node:18-alpine3.15 as builder

WORKDIR /vue-ui

# Copy the package.json and install dependencies
COPY nq_vue_client/package*.json ./
RUN npm install

# Copy rest of the files
COPY nq_vue_client/ .

# Build the project
RUN npm run build

FROM nginx as production-build

#FROM ranadeeppolavarapu/nginx-http3 as production-build

RUN rm /etc/nginx/conf.d/default.conf

#COPY nginx.conf /etc/nginx/
COPY proxy.conf /etc/nginx/

COPY ./conf.d/ /etc/nginx/conf.d/

RUN rm -rf /usr/share/nginx/html/*

COPY --from=builder /vue-ui/dist /usr/share/nginx/html