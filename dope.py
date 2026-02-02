#!/usr/bin/python3
import os
import sys
import argparse 
sys.path.append(os.path.expanduser('/home/log/Desktop/shortcut_to_files/python_files/useful_files/dope'))

def get_shebang(file_) : 
    
    with open(file_) as f :
        firstline = f.readline() 

    if firstline.startswith('#!') : 
        #this isn't exactly correct if i had a newer version of python I think there is a function
        #that can strip the beginning of the line off if you had #!!!!##!! at the front of your line it would strip all of it
        return firstline.lstrip('#!').strip('\n')
    else : 
        #return the default value 
        return '$main'

def chose_reader(parserargs) :
    mode = get_shebang(parserargs.file) 
    if mode == '$main' : 
        import dopemain 
        return dopemain 
    if mode == '$ordered' :
        import dopeordered
        return dopeordered 
    else : 
        print(f"{mode} not in the list",file=sys.stderr) 
        sys.exit(1) 
        
def main() : 
    parser = argparse.ArgumentParser()
    parser.add_argument('file', 
            default = os.path.expanduser('~/Desktop/shortcut_to_files/python_files/useful_files/dope/folder_defaults.txt'),
            help='the file to look at',
            nargs = '?',
            ) 
    parser.add_argument('-c','--command', 
                        help = 'the command that will ran',
                        default = 'mpv'
                       ) 

    args, extraArgs = parser.parse_known_args() 
    reader = chose_reader(args) 
    reader.main(args.file,args.command,extraArgs) 

if __name__ == '__main__' :
    main()
