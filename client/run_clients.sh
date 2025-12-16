#!/bin/bash

if (( $# < 3 )); then
  echo "Usage: $0 <total_number_of_times> <number_of_times> <start_from>"
  exit 1
fi

rm -rf client_times || true
mkdir client_times

rm -rf images || true
mkdir images

x=$1
y=$2
z=$3
echo "Running $y clients out of $x clients starting from c$z"

python3 send_notice_to_dw.py $x

for ((i=z; i<y + z; i++)); do
  python3 client.py scalability $i &
done

wait
echo "All processes completed."

# sleep 

# python3 calculate_time_info.py $x $y
# python3 fetch_results.py  $y $z $x
