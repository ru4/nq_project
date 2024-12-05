# ----------------
# Builder Stage
# ----------------
FROM node:18-slim as builder

# Set the working directory inside the container
WORKDIR /vue-ui

# Copy the package.json and install dependencies
COPY nq_vue_client/package*.json ./
RUN npm install --legacy-peer-deps

# Copy the rest of the application files
COPY nq_vue_client/ .

# Build the project for production
RUN npm run build

# ----------------
# Production Stage
# ----------------
FROM nginx:latest as production-build

# Remove default Nginx configuration
RUN rm /etc/nginx/conf.d/default.conf

# Add custom Nginx configuration
COPY proxy.conf /etc/nginx/
COPY ./conf.d/ /etc/nginx/conf.d/

# Remove the default HTML content
RUN rm -rf /usr/share/nginx/html/*

# Copy built Vue.js files from the builder stage
COPY --from=builder /vue-ui/dist /usr/share/nginx/html

# Expose port 80 for the server
# EXPOSE 80

# # Start Nginx
# CMD ["nginx", "-g", "daemon off;"]
