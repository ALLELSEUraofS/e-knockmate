#define _GNU_SOURCE
#include <sys/socket.h>
#include <sys/un.h>
#include <sys/time.h>
#include <unistd.h>
#include <stdio.h>
#include <string.h>
#include <stddef.h>
#include <errno.h>
/* Transport permission is independent of OS administration. */
static int peer_uid(int fd, uid_t *uid){
    struct ucred c;
    socklen_t n=sizeof c;
    struct timeval t={1,0};

    if(getsockopt(fd,SOL_SOCKET,SO_PEERCRED,&c,&n) ||
       n!=sizeof c ||
       setsockopt(fd,SOL_SOCKET,SO_RCVTIMEO,&t,sizeof t))
        return 0;

    *uid=c.uid;
    return 1;
}

static int peer(int fd,uid_t expected){
    uid_t uid;
    return peer_uid(fd,&uid) && uid==expected;
}

static int communication_allowed(uid_t uid){
    switch(uid){
        case 0:       /* root */
        case 1000:    /* Guest */
        case 1001:    /* ALLELSE */
        case 1116:    /* DEG16 */
        case 1117:    /* DEG17 */
            return 1;
        default:
            return 0;
    }
}
int main(int argc,char **argv){
    if(argc!=2)return 2;
    struct sockaddr_un a={.sun_family=AF_UNIX,.sun_path="\0enok.catalnid"};
    socklen_t len=offsetof(struct sockaddr_un,sun_path)+sizeof("\0enok.catalnid")-1;
    int s=socket(AF_UNIX,SOCK_SEQPACKET|SOCK_CLOEXEC,0);
    char b[128];
    if(s<0)return 1;
    if(strcmp(argv[1],"serve")){
        alarm(3);
        if(connect(s,(void*)&a,len)||!peer(s,1101))return 1;
        if(send(s,argv[1],strlen(argv[1]),MSG_NOSIGNAL)<0)return 1;
        ssize_t n=recv(s,b,sizeof b-1,0);
        if(n<=0)return 1;
        b[n]=0;
        puts(b);
        return !strcmp(b,"denied");
    }
    if(getuid()!=1101||geteuid()!=1101||getgid()!=1101||
       bind(s,(void*)&a,len)||listen(s,4))return 1;
    unsigned count=0;
    for(;;){
        int fd=accept(s,NULL,NULL);
        if(fd<0){if(errno==EINTR)continue;return 1;}
        uid_t caller;
        if(peer_uid(fd,&caller) &&
           communication_allowed(caller)){
            ssize_t n=recv(fd,b,sizeof b,MSG_TRUNC);
            const char *reply="denied";
            if(n==4&&!memcmp(b,"ping",4))reply="pong";
            if(n==6&&!memcmp(b,"status",6)){
                snprintf(b,sizeof b,"catalnid uid=%u pid=%d request=%u model=off caller=%u",getuid(),getpid(),++count,(unsigned)caller);
                reply=b;
            }
            send(fd,reply,strlen(reply),MSG_NOSIGNAL);
        }
        close(fd);
    }
}
