FROM kalilinux/kali-rolling
RUN apt-get update && apt-get install -y nodejs npm ttyd bash curl wget git python3 python3-pip nmap sqlmap nikto hydra whois dnsutils netcat-traditional jq vim nano zip unzip && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY package.json server.js ./
RUN npm install
EXPOSE 8080
CMD ["sh", "-c", "ttyd -W -p 7681 bash & node server.js"]
