FROM node:20-alpine

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .

EXPOSE 5173

# Run Vite with --host so Docker exposes it externally
CMD ["npm", "run", "dev", "--", "--host"]