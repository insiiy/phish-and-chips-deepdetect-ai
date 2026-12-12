import os

url = input("Enter video URL: ")
os.system('ffmpeg -i' + url)
