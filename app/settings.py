import os
APP_NAME="PyChess Studio"
VERSION="5.0.0"
API_URL=os.getenv("PYCHESS_API_URL","http://127.0.0.1:8000")
BG="#091321"
PANEL="#142238"
PANEL_ALT="#1B2E46"
BLUE="#168BFF"
CYAN="#72DFF1"
GREEN="#61D9AA"
TEXT="#EDF5FF"
MUTED="#A3B7CE"
THEMES={
 "Green":("#EAEBC8","#779A58"), "Brown":("#EBD1A6","#A57550"),
 "Blue":("#E5E4C8","#3C5F87"), "Gray":("#C0C2C5","#686B70"),
 "Pink Rose":("#F4C2C2","#9F911F"), "Moss":("#8A9A5B","#FFDB58"),
 "Orange":("#FFA500","#343434"), "Persian":("#D99058","#E5E4E2"),
 "Royal Blue":("#4169E1","#B0E0E6"), "Lake Blue":("#4682B4","#E25822"),
 "Olive":("#808000","#C2B280"), "Black Olive":("#3B3C36","#EAE0C8"),
 "Mint":("#3EB489","#F5F5F5")
}
