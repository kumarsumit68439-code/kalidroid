FROM kalilinux/kali-rolling
RUN apt-get update && apt-get install -y ttyd bash curl git python3 nmap
EXPOSE 8080
CMD ["ttyd", "-W", "-p", "8080", "bash"]
