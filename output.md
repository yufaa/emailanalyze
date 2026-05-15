Failed to process email 19e1cf7cc3209ac4
Traceback (most recent call last):
  File "C:\FileD\CodeStuff\emailAnalyzer\backend\app\email\poller.py", line 69, in poll_once
    await process_single_message(msg)
  File "C:\FileD\CodeStuff\emailAnalyzer\backend\app\email\poller.py", line 26, in process_single_message
    body=body,
         ^^^^
NameError: name 'body' is not defined