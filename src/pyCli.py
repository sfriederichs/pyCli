#!/usr/bin/python3
"""
Generic Python CLI Script v0.1 
Version 0.1 Build 1 (8/18/23)
Author: Stephen Friederichs
License: Beerware License: If you find this program useful and you ever met me, buy me a beer. (I like Saisons)
This script demonstrates the use of the getopt library to parse command-line arguments passed to the Python script.
The following command-line parameters control the behavior of the script:
-h, --help - Shows this screen and exits
-v, --version - Display version information
-l, --license - Display author and license information
-c, --cfgfile=<CFGFILE> - Specify a custom configuration file
-f, --logfilepath=<PATH> - Set the log file path
-e, --loglevel=<LEVEL> - Set log level: DEBUG, INFO, WARNING, ERROR
-b, --branch=<BRANCHPATH> - Create a new project based on this script at the passed BRANCHPATH.
"""

import logging
import logging.config
import getopt
import sys
import datetime
from pathlib import Path
from cliLib import prettyPrint,ynUserPrompt,formatPath,branch,getCliOpts,progId,decodeConfigValue
import configparser
import re

logFilePath = datetime.datetime.now().strftime('logs/log_%H_%M_%d_%m_%Y.log')
logLevel = logging.DEBUG
logFormatStr = '%(asctime)s - %(threadName)s - %(funcName)s  - %(levelname)-8s %(message)s'
config = configparser.ConfigParser(converters={"value": decodeConfigValue})

#Functions to handle command-line arguments

def help(arg=None):
    for line in __doc__.splitlines()[5:]:
        prettyPrint(line)
    sys.exit(0)

def version(arg=None):
    prettyPrint(__doc__.splitlines()[2])
    sys.exit(0)

def license(arg=None):
    prettyPrint(__doc__.splitlines()[4])
    sys.exit(0)

#Adds a file handler for the specified file in the arg
#By default, will remove existing file handlers
def logfilepath(arg,removeHandlers=True):
    global config
    exists,logFilePath = formatPath(arg)

    #Create a new file handler to replace the existing one
    Path(logFilePath).parent.mkdir(parents=True, exist_ok=True)
    fileHandler = logging.FileHandler(logFilePath, 'a')

    #If available, grab the format used in the current file handler
    try:
        formatter = config["handler_logfileHandler"]["formatter"]
        formatStr = config.get("formatter_"+str(formatter), "format", raw=True)
        formatter = logging.Formatter(formatStr)
    except KeyError:
        #Otherwise, use a default one
        formatter = logging.Formatter("%(asctime)s - %(name)s - %(funcName)s - %(threadName)s - %(levelname) -8s - %(message)s")

    fileHandler.setFormatter(formatter)

    #Remove any existing file loggers 
    log = logging.getLogger()

    if removeHandlers:
        for handler in log.handlers:
            if isinstance(handler,logging.FileHandler):
                log.removeHandler(handler)

    log.addHandler(fileHandler)

#Read a config file into the global config
#If exit is true, file must exist, otherwise the program will exit

def cfgfile(arg,exit=True):
    global config
    exists,cfgFilePath = formatPath(arg)

    if exists:
        config.read(cfgFilePath) 
        logging.config.fileConfig(cfgFilePath)
    elif exit:
        print("Unable to find configuration file " + str(cfgFilePath) )
        sys.exit(0)

#Sets the log level for all logging handlers (files, console, etc.)
def loglevel(arg):
    global logLevel

    try:
        if str(arg).upper() == "DEBUG":
            logLevel=logging.DEBUG
        elif str(arg).upper() == "INFO":
            logLevel= logging.INFO
        elif str(arg).upper() == "WARNING":
            logLevel= logging.WARNING
        elif str(arg).upper() == "ERROR":
            logLevel = logging.ERROR
        else:
            raise ValueError
    except ValueError:
        print("Bad logging level")
        help()
        sys.exit(2)


def init():
    global logFilePath
    global logLevel
    global formatStr

    progId(__doc__)

    #Create the directory before configuring file logging
    Path("logs").mkdir(parents=True, exist_ok=True)

    #If it exists, read default.cfg and populate the global config
    cfgfile("cfg/defaults.cfg",exit=False)

    #Read the command-line options from the docstring
    shortOpts,longOpts,funcNames = getCliOpts(__doc__)
    try:
        opts, args = getopt.getopt(sys.argv[1:], "".join(shortOpts), longOpts)
    except getopt.GetoptError as e:
        print("Bad argument(s): "+str(e))
        help()
        sys.exit(2)

    for opt, arg in opts:

        badArg=True

        for shortOpt,longOpt,funcName in zip(shortOpts,longOpts,funcNames):
            if opt in ("-"+shortOpt.strip(":"), "--"+longOpt.strip("=")):
                eval( str(funcName)+"(arg)" )
                badArg = False

        if badArg:
            print("Bad Command line argument: " +str(opt)+ " - " +str(arg))
            help()
            sys.exit(2)

    logging.debug("Initialization complete")

if __name__=="__main__":
    
    init()
