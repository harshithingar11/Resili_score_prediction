# Production Dockerfile for Frontend

# --- build stage ----------------------------------------------------------
FROM node:14 AS build
WORKDIR /app

# install dependencies
COPY package.json package-lock.json* ./
RUN npm install --silent

# copy source and build static assets
COPY . .
RUN npm run build

# --- runtime stage --------------------------------------------------------
FROM nginx:stable-alpine
# remove default nginx static files
RUN rm -rf /usr/share/nginx/html/*

# copy custom nginx config
COPY nginx.conf /etc/nginx/conf.d/default.conf

# copy build artifacts from previous stage
COPY --from=build /app/build /usr/share/nginx/html

# expose port 80 for the web service
EXPOSE 80

# start nginx in foreground
CMD ["nginx","-g","daemon off;"]
