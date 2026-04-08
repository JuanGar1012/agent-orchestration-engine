FROM node:20-alpine

WORKDIR /app

COPY ui/package.json ./
COPY ui/tsconfig.json ./tsconfig.json
COPY ui/tsconfig.node.json ./tsconfig.node.json
COPY ui/vite.config.ts ./vite.config.ts
COPY ui/tailwind.config.ts ./tailwind.config.ts
COPY ui/postcss.config.js ./postcss.config.js
COPY ui/index.html ./index.html
COPY ui/src ./src

RUN npm install

EXPOSE 5173

CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]

