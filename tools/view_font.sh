#!/bin/sh
# Render the full printable ASCII character set in separated text groups.

set -eu

font_path="${1:-./termino.flf}"

render() {
	figlet -f "$font_path" "$1"
}

render 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
render 'abcdefghijklmnopqrstuvwxyz'
render '0123456789'
render '!"#$%&'
render "'"
render '()*+,-./'
render ':;<=>?@[\]^_`{|}~'
