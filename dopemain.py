#!/usr/bin/python3 

#Dope - plays a random video from a folder file. 

#Copyright (C) 2020 Logan Andersen

#This program is free software: you can redistribute it and/or modify
#it under the terms of the GNU General Public License as published by
#the Free Software Foundation, either version 3 of the License, or
#(at your option) any later version.

#This program is distributed in the hope that it will be useful,
#but WITHOUT ANY WARRANTY; without even the implied warranty of
#MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#GNU General Public License for more details.

#You should have received a copy of the GNU General Public License
#along with this program.  If not, see <https://www.gnu.org/licenses/>.

import sys
import subprocess
import os 
import pickle 
import re
import random 

def parse_folderlist(folderlist):
    with open(folderlist) as f : 
        for i in f :
            #disregaurd all whitespace only lines
            if i.isspace() : 
                continue
            #check to see if we are using the quotation syntax, if so then grab the filename , If it has a hashtag in front then do nothing
            if i[0] == '#' :
                continue
            elif i[0] == '"' :
                par = i[1:].partition('"')
                filename = par[0] 
                #remoce newlines and make command seperated by spaces
                leftovers = par[2].strip() 
                yield Command(filename,*leftovers.split(' '))
            else :
                commands = i.strip() 
                yield Command(*commands.split(' '))
class Command :
    def __init__(self,filename,mode='single',regex=r'.*') :
        #the if statements turn empty strings back to the default. 
        self.filename = os.path.expanduser(filename)
        if mode == '' :
            mode = 'single'
        self.mode = mode
        if regex == '' :
            regex = '.*'
        self.regex = re.compile(regex)

    def __repr__(self):
        return f'Command({self.filename},{self.mode},{self.regex})'

def get_all_files(folder) :
    items = tuple(os.scandir(folder))
    files = tuple(filter(lambda i : os.path.isfile(i) , items)) 
    folders = tuple(filter(lambda i : os.path.isdir(i), items))
    for i in files : 
        yield i 
    for i in folders :
        yield from get_all_files(i) 

def command_to_files(command): 
    if command.mode == 'single':
        return filter(lambda i : command.regex.match(i.name) ,os.scandir(command.filename))
    elif command.mode == 'recursive' :
        return filter(lambda i : command.regex.match(i.name), get_all_files(command.filename))
    elif command.mode == 'file' :
        return (command.filename,) 

def main(filename,bashcmd='mpv',extraArgs=[]) :
    files = [] 
    for command in parse_folderlist(filename) :
        files.extend(command_to_files(command))
    selected = random.choice(files) 
    if hasattr(selected,'path') : 
        runpath = selected.path
    else : 
        runpath = selected
    print(runpath) 
    subprocess.run([bashcmd,runpath])

if __name__ == '__main__' :
    main(os.path.expanduser('~/Desktop/shortcut_to_files/python_files/useful_files/dope/folder_defaults.txt'))
