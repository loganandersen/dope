#!/usr/bin/python3 

#dopeordered.py - plays a list of files on order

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

#Email me at LoganAndersen@mailfence.com



import sys
import subprocess
import os 
import pickle 
import re
import random 
import argparse

#this part may be unstable I don't know
#fixed error to make strip regex non greedy for quoted things.
#I really shouldn't have been patching it so much but whatever
STRIP_REGEX = re.compile(r'(".*?")|((?<=\s).+?\s)') 
def split_keep_quotes(string) :
    """returns a list with the words in a string with the whitespace removed. while keeping things in quotes as how they are"""
    x = [ i.strip().strip('"') for i in (filter(lambda x : bool(x.strip()),filter(bool,STRIP_REGEX.split(string))))]
    #print(x) #TEST STUFF
    return x 

def get_sort_value(regex,filename) : 
    search = regex.search(filename) 
    if search == None :
        print('faled to find sorting regex in ',filename,file=sys.stderr)
        sys.exit(1)
    else : 
        return search[0]

class FolderCommand :
    #folder (foldername) (memtag) (sortregex) (playrange) [filter regex] 
    #playrange a-b would play from a-b and then move to the next command 
    def __init__(self,foldername,memorytag,sortregex,playrange,filterregex=r'.*') :
        #the if statements turn empty strings back to the default. 
        self.foldername = os.path.expanduser(foldername)
        self.memtag = memorytag
        self.sortregex = re.compile(sortregex) 
        self.filterregex = self.regex_check(filterregex)
        self.playrange = self.range_modify(playrange,foldername,self.filterregex) 
        self.COMMANDTYPE = 'folder'

    def get_sorted_files(self) :
        return tuple( sorted ( 
                        filter (self.filterregex.search , map( lambda x : x.path ,filter(
                            os.DirEntry.is_file ,os.scandir(self.foldername)) 
                            )) ,
                        key = lambda fn : get_sort_value(self.sortregex,fn) ,
                      )
                    )

    def __repr__(self):
        return f'Command({self.foldername},{self.memtag},{self.sortregex},{self.playrange},{self.filterregex})'

    @staticmethod 
    def range_modify(rangestring:str,foldername:str,filterregex) : 
        #actally now that I think about it I would like it if I just replaced * with the maximum number instead
        first,waste,last = rangestring.partition('-') 
        first = int(first) - 1 
        if last == '*' :
            #this might not work
            last = len(tuple(filter(filterregex.search, (os.listdir(foldername)))))-1
        else : 
            last = int(last) -1
        return (first, last) 

    @staticmethod
    def regex_check(regex) : 
        """checks if there is an empty string for the regex and if so returns a regex that matches everything""" 
        if regex == '' :
            regex = '.*'
        return re.compile(regex)

class MemoryCommand :
    #memory memory file , sets the memory file to memory filename
    def __init__(self,filename) :
        self.filename = filename
        self._filetext = None
        self.COMMANDTYPE = 'memory'
            
class FileCommand : 
    #file (filename) (memtag) 
    def __init__ (self,filename,memtag) :
        self.filename = filename 
        self.memtag = memtag 
        self.COMMANDTYPE = 'file'
        self.playrange = (0,0) 

class MemFileCommand : 
    def __init__(self,tag,number,playmode) : 
        self.tag = tag
        self.number = int(number)
        self.playmode = playmode 
    def to_text(self) :
        return ' '.join((self.tag,str(self.number),self.playmode))
        


class Player : 
    def __init__(self,readfile,process='mpv',reset=False,commands=(),memfile=None) :
        self.readfile = readfile 
        self.commands = list(commands) 
        self.process = process.split()  
        self.memfile = memfile
        self.memorycommands = [] 
        self.cmddict = dict()
        self.reset = reset

    def run(self) : 
        self.do_memory_file_steps()
        self.play_next_video(self.process) 
        self.rewrite_memory_file()

    def move_and_save(self,movement) :
        self.do_memory_file_steps()
        self.move_many_times(movement) 
        self.rewrite_memory_file() 

    def go_to_and_save(self, position) :
        self.do_memory_file_steps()
        self.go_to_file_position(position)
        self.rewrite_memory_file() 

    def do_memory_file_steps(self) :
        self.parse_file(self.readfile)
        self.interperete_commands() 
        self.get_memory_file(self.reset) 
        self.read_memory_file()
        self.check_and_fix_memory_file() 

    def make_filename_list(self,fromstart=False,mode='all') :
        if fromstart : 
            self.do_memory_file_steps()  

        #make an lside and an rside. Everything before play should be on the right side
        #This is because we want to create a loop where going backwards will take you to the page before
        lside = []
        rside = []
        beforeplay = True 
        for cmd in self.memorycommands :
            files = self.get_files_from_command(self.cmddict[cmd.tag])
            if cmd.playmode == '<' :
                lside.extend(files[cmd.number:])
                rside.extend(files[:cmd.number]) 
                beforeplay = False
            elif beforeplay :
                rside.extend(files) 
            else : 
                lside.extend(files)

        if mode == 'circular' :
            finalfiles = lside + rside 
        elif mode == 'all' :
            finalfiles = rside + lside 
        elif mode == 'print' : 
            finalfiles = lside 
        elif mode == 'full' :
            finalfiles = rside + lside + lside[:1]
        elif mode == 'memory' :
            finalfiles = [self.memfile]

        return finalfiles 


    def reset_memory_file(self) : 
        self.parse_file(self.readfile) 
        self.interperete_commands() 
        self.make_new_memory_file() 

    def play_next_video(self,bashcmd='mpv') :
        for i in self.memorycommands : 
            if i.playmode == '<' :
                playcmd = i
                break 
        else :
            print('no commands to play',file=sys.stderr) 
            sys.exit(1) 

        videos = tuple(self.get_files_from_command(self.cmddict[playcmd.tag]))

        subprocess.run(bashcmd + [videos[playcmd.number],]) 
        self.move_to_next_video()

    def move_to_next_video(self) : 
        for number,cmd in enumerate(self.memorycommands) :
            if cmd.playmode == '<':
                playcmd = cmd 
                playcmdnum = number
                nextcmdnum = number + 1 
                break 
        else :
            print('no commands to play',file=sys.stderr) 
            sys.exit(1) 

        rangemax = self.cmddict[playcmd.tag].playrange[1] 
        if playcmd.number < rangemax :
            self.memorycommands[playcmdnum].number += 1
        else :
            self.memorycommands[playcmdnum].playmode = '-'
            if  nextcmdnum < len(self.memorycommands) : 
                self.memorycommands[nextcmdnum].playmode = '<'

    def move_to_previous_video(self) :
        for number,cmd in enumerate(self.memorycommands) :
            if cmd.playmode == '<':
                playcmd = cmd 
                playcmdnum = number
                nextcmdnum = number - 1
                break 
        #XXX This makes it so you cannot move backwards if you are at the end of the file
        #What I should do instead is assume you are at the last command and then go from there
        else :
            print('no commands to play',file=sys.stderr) 
            sys.exit(1) 

        rangemin = self.cmddict[playcmd.tag].playrange[0] 
        if playcmd.number >= rangemin :
            self.memorycommands[playcmdnum].number -= 1
        else :
            self.memorycommands[playcmdnum].playmode = '-'
            if  nextcmdnum >= 0 : 
                self.memorycommands[nextcmdnum].playmode = '<'

    def move_many_times(self,times) :
        if times == 0 : 
            pass
        elif times > 0 :
            for i in range(times) :
                self.move_to_next_video()
        else : 
            for i in range(-times) :
                self.move_to_previous_video() 

    #resets the commands
    def reset_commands(self) : 
        if len(self.memorycommands) > 0 :
            for cmd in self.memorycommands :
                cmd.playmode = '-' 
                cmd.number = self.cmddict[cmd.tag].playrange[0]

            self.memorycommands[0].playmode = '<'
                


    #this is a silly way to do it.
    #but it works
    def go_to_file_position(self,pos) :
        self.reset_commands() 
        #move over and over again till you get to the position
        self.move_many_times(pos)

    def parse_file(self,filename) : 
        with open(filename,'r') as f : 
            for line in f : 
                if not line.strip().startswith('#') :
                    items = split_keep_quotes(line)
                    split_keep_quotes(line)
                    if items != [] :
                        commandtype = items[0]
                        othercommands = items[1:] 
                        self.commands.append(self.make_command(commandtype,othercommands)) 

    def get_memory_file(self,reset=False) :
        memfile = self.memfile
        if not os.path.exists(self.memfile) or reset :
            self.make_new_memory_file() 

        self.open_memory_file() 

    def check_and_fix_memory_file(self) :
        #there should be a 1 to 1 correspondance between file and folder commands and memory commands 
        relevantcommands = [i for i in self.commands if i.COMMANDTYPE not in ('memory',) ]
        if len(relevantcommands) != len(self.memorycommands) :
            self.make_new_memory_file() 
            self.open_memory_file() 
            self.read_memory_file(flushcmd=True) 

    def make_new_memory_file(self) :
        isfirst = True 
        def make_line(command) :
            nonlocal isfirst 

            memorytag = command.memtag 
            #find playmode 
            if isfirst : 
                playmode = '<'
                isfirst = False 
            else : 
                playmode = '-' 

            #find filenum 
            if command.COMMANDTYPE == 'file'  : 
                filenum = '0' 
            elif command.COMMANDTYPE == 'folder' : 
                filenum = command.playrange[0] 
            else : 
                raise Exception('invalid command in memory file') 

            return ' '.join((memorytag,str(filenum),playmode)) 

        newfile = '\n'.join(map(make_line , filter(lambda cmd : cmd.COMMANDTYPE not in ('memory',), self.commands)))
        with open(self.memfile,'w') as f:
            f.write('')
            f.write(newfile) 

    def open_memory_file(self) : 
        fname = (self.memfile) 
        with open(fname,'r') as f: 
            self.memorytext = f.read() 


    def read_memory_file(self,flushcmd=False) : 
        #restart the commands if it is wanted 
        if flushcmd :
            self.memorycommands = []
        for line in filter(bool,self.memorytext.split('\n')) :
            args = line.split(' ')
            self.memorycommands.append(MemFileCommand(*args)) 

    def rewrite_memory_file(self) :
        newfile = '\n'.join((i.to_text() for i in self.memorycommands))
        with open(self.memfile,'w') as f:
            f.write(newfile) 

    def interperete_commands(self) :
        for cmd in self.commands : 
            #print(cmd) #TEST STUFF
            if cmd.COMMANDTYPE == 'memory' :
                self.memfile = cmd.filename 
            else : 
                self.cmddict[cmd.memtag] = cmd 

    def get_files_from_command(self,command) : 
        if command.COMMANDTYPE == 'file' : 
            return (command.filename,)
        elif command.COMMANDTYPE == 'folder' : 
            return command.get_sorted_files() 
        else :
            raise Exception('Invalid command to get files from') 

    def make_command(self,commandtype,othercommands) :
        if commandtype == 'memory' :
            return MemoryCommand(othercommands[0]) 
        elif commandtype == 'file' :
            return FileCommand(othercommands[0], othercommands[1])
        elif commandtype == 'folder' :
            return FolderCommand(*othercommands)
        else : 
            print('invalid command',commandtype,file=sys.stderr)
            sys.exit(1) 

def main(filename,process='mpv',extraArgs=()) :
    extraArgs = list(extraArgs)
    parser = argparse.ArgumentParser() 
    parser.add_argument('-r','--reset',action='store_true',help='resets the memoryfile')
    parser.add_argument('-p','--print',help='prints the filenames c for circular, press p for default, a for all, or f for all and then print the current file ')
    parser.add_argument('-m','--move',type=int,help='moves by n spaces, forward or backward') 
    parser.add_argument('-b','--backward',action='store_true',help='move backward 1 space') 
    parser.add_argument('-f','--forward',action='store_true',help='moves forward 1 space') 
    parser.add_argument('-j','--jump',type=int,help='moves to file n') 
    options = parser.parse_args(extraArgs)

    if options.forward :
        options.move=1
    elif options.backward :
        options.move=-1
    
    player = Player(filename,process,options.reset)
    if options.reset :
        player.reset_memory_file() 
        print(f'{player.readfile} has been reseted')
    elif options.print != None : 
        if options.print == 'c' :
            mode = 'circular'
        elif options.print == 'p' : 
            mode = 'print'
        elif options.print == 'a' :
            mode = 'all'
        elif options.print == 'f':
                mode='full'
        elif options.print == 'm' :
            mode = 'memory'
        else : 
            print("invalid options for print, use p, f, a, or c") 
            sys.exit(2) 
        filenames = player.make_filename_list(fromstart=True,mode=mode) 
        for i in filenames :
            print(i) 
    elif options.move != None :
        player.move_and_save(options.move)
        print('moved',options.move,'spaces')
    elif options.jump != None : 
        player.go_to_and_save(options.jump)
        print('jumped to',options.jump)
    else :
        player.run()


if __name__ == '__main__' :
    main(os.path.expanduser('~/Desktop/shortcut_to_files/python_files/useful_files/dope/ordered_defaults.txt'),extraArgs=sys.argv[1:])

