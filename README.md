# Gofer Your Friendly AI agent

Gofer is an AI agent that uses the power of Openrouter
and free LLM models in the form of an app.  Now you can
forget about writing lengthy programs to interact
with your model.  Getting answers to queries is just a
few button clicks with this app.

With the power of Tkinter and YAML, you get a simple yet
versatile interface for your LLM prompting.

# Getting started

Make sure you have python libraries that are provided in
the `requirements.txt` file.  This is a Python Tkinter
based app.  You also need an Openrouter key to make your
app interact with your LLM through Openrouter.  So, make sure
you have Tkinter and Openrouter dependencies installed first.
Create an Openrouter account and generate a key which you
can use for model interactions.

Set your environment variable `OPENROUTER_API_KEY` to your
Openrouter API key.

# How to use Gofer

First, start Gofer from your terminal and observe the app come up. 
Instructions to use Gofer are given on the top.
Below the instructions, select a model of your choice and then 
move on to choose the prompts.  Select 
a system prompt from the list.  Then, move on to select the user 
prompt from the second list.  Make sure your system prompt sets the
context for the user prompt.

Click submit after you finish with your selections.

Once you start your Gofer session, you can continuously interact with
your favourite LLMs changing their selections and prompts.  Note that
your usage limits will depend on your LLM type.

The prompts and models available for selection can be changed via the YAML file.

Changes to the YAML file require a restart of the app.
