#!/bin/sh
printf 'Continue? [y/N] '
read -r answer
printf 'ANSWER=[%s]\n' "$answer"
case "$answer" in
  y|Y|yes|YES) echo MATCH ;;
  *) echo NOMATCH ;;
esac
