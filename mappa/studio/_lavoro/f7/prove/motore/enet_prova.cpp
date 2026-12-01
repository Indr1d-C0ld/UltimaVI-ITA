// Prova F7 (motore.md): ENet di ScummVM 2.9 (backends/networking/enet/source), ospite e ospitato in un processo,
// solo su 127.0.0.1. L'ospite manda lo "stato" (un pacchetto affidabile), il cliente risponde con un "comando".
#include "enet.h"
#include <cstdio>
#include <cstring>
int main() {
  if (enet_initialize() != 0) { puts("init fallita"); return 1; }
  ENetAddress a; enet_address_set_host(&a, "127.0.0.1"); a.port = 0; // porta scelta dal sistema
  ENetHost *ospite = enet_host_create(&a, 4, 2, 0, 0);
  if (!ospite) { puts("ospite non creato"); return 1; }
  ENetAddress dove; dove.host = ospite->address.host; dove.port = ospite->address.port;
  if (dove.port == 0) { // ENet non rilegge la porta: la chiediamo al socket
    ENetAddress b; enet_socket_get_address(ospite->socket, &b); dove.port = b.port; }
  printf("ospite su 127.0.0.1:%u (4 posti, 2 canali)\n", dove.port);
  ENetHost *cliente = enet_host_create(nullptr, 1, 2, 0, 0);
  ENetPeer *verso = enet_host_connect(cliente, &dove, 2, 0);
  int connessi = 0, ricevuti_dal_cliente = 0, ricevuti_dall_ospite = 0; ENetEvent e;
  for (int giro = 0; giro < 400 && (ricevuti_dal_cliente < 1 || ricevuti_dall_ospite < 1); giro++) {
    while (enet_host_service(ospite, &e, 5) > 0) {
      if (e.type == ENET_EVENT_TYPE_CONNECT) { connessi++;
        const char *stato = "{\"gm\":161070409,\"x\":307,\"y\":352,\"z\":0,\"karma\":75}";
        enet_peer_send(e.peer, 0, enet_packet_create(stato, strlen(stato)+1, ENET_PACKET_FLAG_RELIABLE)); }
      else if (e.type == ENET_EVENT_TYPE_RECEIVE) { ricevuti_dall_ospite++;
        printf("l'ospite riceve sul canale %u: %s\n", e.channelID, (char*)e.packet->data); enet_packet_destroy(e.packet); }
    }
    while (enet_host_service(cliente, &e, 5) > 0) {
      if (e.type == ENET_EVENT_TYPE_RECEIVE) { ricevuti_dal_cliente++;
        printf("il cliente riceve: %s\n", (char*)e.packet->data); enet_packet_destroy(e.packet);
        const char *cmd = "{\"membro\":2,\"azione\":\"muovi\",\"dx\":1,\"dy\":0}";
        enet_peer_send(verso, 1, enet_packet_create(cmd, strlen(cmd)+1, ENET_PACKET_FLAG_RELIABLE)); }
    }
  }
  printf("connessioni: %d; pacchetti al cliente: %d; all'ospite: %d\n", connessi, ricevuti_dal_cliente, ricevuti_dall_ospite);
  enet_peer_disconnect_now(verso, 0); enet_host_destroy(cliente); enet_host_destroy(ospite); enet_deinitialize();
  return (connessi == 1 && ricevuti_dal_cliente == 1 && ricevuti_dall_ospite == 1) ? 0 : 2;
}
