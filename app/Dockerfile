# The app as an image: Python, plus the two files that the app needs. The tests stay out.
# There is no RUN on purpose: only copying means that one computer can build it for Intel and for ARM.
FROM python:3.12-slim
WORKDIR /app
COPY server.py backlog.txt ./
# show what the app prints at once, not when it stops
ENV PYTHONUNBUFFERED=1
# not root: this is the user "nobody"
USER 65534
EXPOSE 8000
# "docker stop" then does the same as Ctrl+C, and the app stops at once
STOPSIGNAL SIGINT
CMD ["python", "server.py"]
