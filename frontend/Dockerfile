# Build Stage
FROM node:20-alpine AS build

WORKDIR /app

# Install dependencies
COPY package*.json ./
RUN npm install

# Copy source code
COPY . .

# Pass in the backend URL at build time
ARG VITE_API_URL
ENV VITE_API_URL=$VITE_API_URL

# Build the Vite app
RUN npm run build

# Serve Stage
FROM nginx:alpine

# Copy the built assets to Nginx
COPY --from=build /app/dist /usr/share/nginx/html

# Expose port 80 for Cloud Run
EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
