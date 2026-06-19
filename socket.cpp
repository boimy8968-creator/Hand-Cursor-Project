#include<windows.h>
#include<winsock2.h>
#include<iostream>
#include<ws2tcpip.h>
using namespace std;

WSADATA wsaData;



int main(){
    struct sockaddr_in server_addr;
    int result = WSAStartup(MAKEWORD(2, 2), &wsaData);
    SOCKET sock = socket(AF_INET, SOCK_DGRAM, 0);
    server_addr.sin_family = AF_INET;
    server_addr.sin_addr.s_addr = inet_addr("127.0.0.1");
    server_addr.sin_port = htons(5005);
    bind(sock, (struct sockaddr*)&server_addr, sizeof(server_addr));
    while (true){
        char buffer[1024];
        int bytes_rec = recvfrom(sock, buffer, 1024, 0, nullptr, nullptr);
        if (bytes_rec > 0){
            buffer[bytes_rec] = '\0';
            int x,y;
            if (sscanf(buffer, "MOVE:%d:%d", &x, &y) == 2){
                SetCursorPos(x, y);
            }
            else if (strcmp(buffer, "GRAB") == 0){
                mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0,0);
            }
            else if (strcmp(buffer, "DROP") == 0){
                mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0,0);
            }
        }
    }
    cout << result;

}

