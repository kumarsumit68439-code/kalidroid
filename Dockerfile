FROM kalilinux/kali-rolling
RUN apt-get update && apt-get install -y nodejs npm ttyd bash curl wget git python3 python3-pip python3-fastapi python3-uvicorn nmap sqlmap whois dnsutils netcat-traditional jq && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY package.json server.js fastapi_worker.py ./
RUN npm install
EXPOSE 8080
CMD ["sh", "-c", "ttyd -W -p 7681 bash & uvicorn fastapi_worker:app --host 127.0.0.1 --port 8000 & node server.js"]
