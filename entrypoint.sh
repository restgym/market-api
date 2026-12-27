#!/usr/bin/env bash
# Starts Market in RESTgym: see /infrastructure/api/restgym-api.sh

source /infrastructure/api/restgym-api.sh

RESTGYM_PROXY_SCRIPTS=(/api/scripts/auth.py)

restgym_run_api 8080 \
    java -javaagent:/infrastructure/jacoco/org.jacoco.agent-0.8.12-runtime.jar=includes=*,output=tcpserver,port=12345,address=127.0.0.1 \
        -Dfile.encoding=UTF-8 \
        -Dserver.port=8080 \
        -jar /api/market-api.jar
