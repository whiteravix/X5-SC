// XG5 web payload: serves the store's catalog and queue over the console's LAN address.
// Started by the app through the ELF loader (port 9021); keeps running after the app closes.
#include <arpa/inet.h>
#include <netinet/in.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

#include "www.h"

#define PORT 8090
#define STATE_DIR "/data/XG5"

static volatile sig_atomic_t stopping;

// The address the console uses on the LAN: a connected UDP socket picks its route without sending.
// Asked once: a route change mid-session must not make the address the user wrote down move.
static void lan_address(char *out, size_t size) {
  static char cached[64];
  if (cached[0]) { snprintf(out, size, "%s", cached); return; }
  const int fd = socket(AF_INET, SOCK_DGRAM, 0);
  if (fd < 0) { snprintf(out, size, "0.0.0.0"); return; }
  struct sockaddr_in peer = {0};
  peer.sin_family = AF_INET;
  peer.sin_port = htons(53);
  inet_pton(AF_INET, "192.0.2.1", &peer.sin_addr);
  struct sockaddr_in self = {0};
  socklen_t length = sizeof self;
  if (connect(fd, (struct sockaddr *)&peer, sizeof peer) ||
      getsockname(fd, (struct sockaddr *)&self, &length) ||
      !inet_ntop(AF_INET, &self.sin_addr, out, size))
    snprintf(out, size, "0.0.0.0");
  close(fd);
  if (strcmp(out, "0.0.0.0")) snprintf(cached, sizeof cached, "%s", out);
}

static void stop(int signal_number) { (void)signal_number; stopping = 1; }

static void send_all(int fd, const char *data, size_t size) {
  while (size) {
    const ssize_t sent = send(fd, data, size, 0);
    if (sent <= 0) return;
    data += sent;
    size -= (size_t)sent;
  }
}

static void reply(int fd, int code, const char *type, const char *body, size_t size) {
  char head[256];
  const char *reason = code == 200 ? "OK" : code == 404 ? "Not Found" : "Error";
  const int length = snprintf(head, sizeof head,
    "HTTP/1.1 %d %s\r\nContent-Type: %s\r\nContent-Length: %zu\r\nConnection: close\r\n"
    "Cache-Control: no-store\r\n\r\n", code, reason, type, size);
  send_all(fd, head, (size_t)length);
  if (size) send_all(fd, body, size);
}

static void reply_text(int fd, int code, const char *type, const char *text) {
  reply(fd, code, type, text, strlen(text));
}

static void serve_file(int fd, const char *path) {
  FILE *file = fopen(path, "rb");
  if (!file) return reply_text(fd, 404, "application/json", "{\"error\":\"not ready\"}");
  if (fseek(file, 0, SEEK_END)) { fclose(file); return reply_text(fd, 500, "text/plain", "error"); }
  const long size = ftell(file);
  rewind(file);
  char *body = malloc((size_t)size + 1);
  if (!body || fread(body, 1, (size_t)size, file) != (size_t)size) {
    free(body); fclose(file); return reply_text(fd, 500, "text/plain", "error");
  }
  fclose(file);
  reply(fd, 200, "application/json", body, (size_t)size);
  free(body);
}

static void handle(int fd) {
  char request[8192];
  const ssize_t got = recv(fd, request, sizeof request - 1, 0);
  if (got <= 0) return;
  request[got] = 0;
  char method[8], path[2048];
  if (sscanf(request, "%7s %2047s", method, path) != 2) return;
  if (strcmp(method, "GET") && strcmp(method, "HEAD")) return reply_text(fd, 405, "text/plain", "method");
  if (!strcmp(path, "/") || !strcmp(path, "/index.html"))
    return reply(fd, 200, "text/html; charset=utf-8", (const char *)WWW_INDEX, sizeof WWW_INDEX - 1);
  if (!strcmp(path, "/api/health")) {
    char address[64], body[160];
    lan_address(address, sizeof address);
    snprintf(body, sizeof body, "{\"ok\":true,\"ip\":\"%s\",\"port\":%d}", address, PORT);
    return reply_text(fd, 200, "application/json", body);
  }
  if (!strcmp(path, "/api/games")) return serve_file(fd, STATE_DIR "/state/web/games.json");
  if (!strncmp(path, "/api/part-", 10) && path[10] >= '0' && path[10] <= '3' && !path[11]) {
    char file[128];
    snprintf(file, sizeof file, STATE_DIR "/state/catalog/part-%c.json", path[10]);
    return serve_file(fd, file);
  }
  reply_text(fd, 404, "application/json", "{\"error\":\"unknown\"}");
}

int main(void) {
  signal(SIGTERM, stop);
  signal(SIGINT, stop);
  signal(SIGPIPE, SIG_IGN);
  const int server = socket(AF_INET, SOCK_STREAM, 0);
  if (server < 0) { perror("socket"); return 1; }
  const int yes = 1;
  setsockopt(server, SOL_SOCKET, SO_REUSEADDR, &yes, sizeof yes);
  struct sockaddr_in address = {0};
  address.sin_family = AF_INET;
  address.sin_addr.s_addr = htonl(INADDR_ANY);
  address.sin_port = htons(PORT);
  if (bind(server, (struct sockaddr *)&address, sizeof address) || listen(server, 16)) {
    perror("bind/listen");
    return 1;
  }
  printf("XG5 web payload on port %d\n", PORT);
  fflush(stdout);
  while (!stopping) {
    const int client = accept(server, NULL, NULL);
    if (client < 0) continue;
    handle(client);
    close(client);
  }
  close(server);
  return 0;
}
