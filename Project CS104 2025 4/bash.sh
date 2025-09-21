#!/bin/bash

echo "Time,Level,Content,EventId,EventTemplate"
awk '
BEGIN {
OFS = ","
error_count=0

}
{
 line=$0
 #Finding the first instance of [] for time stamp
 s_1=index(line,"[")
 e_1=index(line,"]")
 if (s_1==1 && e_1==2) {
print "Invalid Log file"
error_count++
            next
  }
  else {
    time_stamp=substr(line,s_1+1,e_1-s_1-1)
    rest=substr(line,e_1+1)
  }
  #finding different kinds of
  s_2=index(rest,"[")
  e_2=index(rest,"]")
  # Validate level format
        if (e_2 <= s_2) {
            print "[ERROR] Missing log level in line", NR >> "'"$LOG_ERRORS"'"
            error_count++
            next
        }
  if(e_2>s_2) {
    level=substr(rest,s_2+1,e_2-1-s_2)
    final_s=substr(rest,e_2+1)
  }
  content=final_s
  # Event pattern matching
  if (index(final_s,"workerEnv.init() ok")>0) {
    eventId="E2"
    eventTemplate="workerEnv.init() ok <*>"
  }
  else if (index(final_s,"jk2_init() Found child")>0) {
    eventId="E1"
    eventTemplate="jk2_init() Found child <*> in scoreboard slot <*>"
  }
  else if ( index(final_s,"mod_jk child workerEnv in error state")>0) {
    eventId="E3"
    eventTemplate="mod_jk child workerEnv in error state <*>"
  }
  else if (index(final_s,"Directory index forbidden by rule:")>0) {
    eventId="E4"
    eventTemplate="[client <*>] Directory index forbidden by rule: <*>"
  }
  else if (index(final_s,"jk2_init() Can'\''t find child")>0) {
    eventId="E5"
    eventTemplate="jk2_init Can'\''t find child <*> in scoreboard"
  }
  else if (index(final_s,"mod_jk child init")>0) {
    eventId="E6"
    eventTemplate="mod_jk child init <*> <*>"
  }
  else {
    eventId=" "
    eventTemplate=" "
  }
  
print time_stamp, level, content, eventId, eventTemplate
}
' "$1" 


