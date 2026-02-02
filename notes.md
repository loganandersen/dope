# Dope #

Dope is a video player that takes a random video from a folder list and then plays it before exiting.

I may make dope splice short videos between long ones later on. 

## folder tree commands ##
The over all syntax I want from this is you put down the folder and then you put down how you want it looked through. Like folder recursive would mean recursively go through the children of the folder , folder single would just be the folder, 

folder recursive (grep statement) would pull all the things with that statement.

```
(foldername) recursive [regex statement]   : This will look for maches in the folder and all of its children
(foldername) single [regex statement]      : This will look for matches of the regex satement in just the folder listed 
(foldername) recursive                     : This will get all the items in the folder and its children
(foldername) single                        : This will get all the items in the folder 
(filename) file                            : This will add filename to the list
(foldername)                               : allais for foldername single.

```

newlines will delimit the commands.
spaces will seperate the elements, if you need to use spaces then wrap the item in double quotes " " please note that this only works with the first character of each line. Put a # to comment out lines.

## ordered folder tree commands ##

The list index will be saved in memory file. If more than one of these are present it will play it in order 

```
memory (memory file)                                                                 : sets the memory file to memory filename
folder (foldername) (memtag) (regex for sorting) (range1-range2) [regex for filtering]               : This will take a bunch of files and then sort them with the regex and play the next episode
file (filename) (memtag)                                                             : this will play a file 
```

example file 

```
memory onisama.dat
folder "onisama e.." onisama1  \d\d .*\.avi 
folder "onisama e.. extras"  onisama2  \d\d 
```

this would play all of the episodes of onisama e and save the current episode the user is on at memtage in onisama.dat 

## memory file syntax ## 

each line would be a command and it would go like this 

```
(memtag) (number) (<< if this file is playing)  
``` 
## choosing which parser to use ## 

the language for this would the number appended to the first line and it would look like this 

```
#!(path to parser script)
#!$(shortcut name for a parser) 
```

this would define the parser type if there isn't any one in a command the user used 


##meta language commands## 

the meta langauge would allow you to play 1 file and then go to another one. with certain rule. you would either put down 
[block] tags to denote a block or you could put down file tags to denote a block. blocks would be nested it would look like this 


list of commands

```
file commands :

fchoose (filename)   : runs the parser defined on the file 
fnormal (filename)   : runs the normal parser on a file 
fordered (filename)  : runs the ordered parser on a file  (these file commands may be removed) 


Block commands 

normal { (list of commands for normal parser) }   : treats the things in the brackets like a file
ordered { (list of commands for ordered parser}   : uses the ordered parser to parse a set of strings. 
random { (list of other commands) }               : runs a random command in the block
sequential { list of other commands}              : runs each of the commands in the block in order 

Other commands 

player              : opens up the player in case the user wants to loop the command over and over again.
```
