# build env
FROM node:21.7.1-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . ./
RUN npm run build
# RUN npm install --registry=https://registry.npmmirror.com
CMD cp -r build result_build
