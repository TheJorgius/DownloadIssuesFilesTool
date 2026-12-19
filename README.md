QUICK USER MANUAL - GitHub Issues Downloader
===================================================

📂 IMPORTANT FILES IN THE FOLDER:
--------------------------------------
1. config.txt
   ➜ Configuration file (repo, token, prefixes, etc.)

2. GitHub extraction Session 0003.exe script
   ➜ The executable program. Double-click or run it from CMD!

3. downloaded_files.txt
   ➜ Saves files that have already been processed so that they are not downloaded again. (This will appear after running the program for the first time)

---------------------------------------------------
⚙️ WHAT DOES THIS PROGRAM DO?
---------------------------------------------------
- Searches for files (PDF, ZIP, images, etc.) in the issues of a GitHub repository.
- Automatically opens download links in the browser.
- Moves those files to separate folders (based on prefixes in the name).
- Prevents the same file from being downloaded more than once.

---------------------------------------------------
🛠️ HOW TO USE IT (QUICK STEPS):
---------------------------------------------------
1. Edit the config.txt file with your data:
---------------------------------------------------
repo = user/repository
token = your_personal_github_token
labels = label1,label2  # (optional)
prefixes = 2713,4250
download_folder = C:\Users\YourUser\Downloads
wait_seconds = 20
history = downloaded_files.txt
---------------------------------------------------
2. Run the program:
   - Double-click on Script GitHub extraction Session 0003.exe

3. The program will automatically:
   - Search for issues with labels (if defined).
   - Open links to files containing the prefixes.
   - Wait for the specified time (wait_seconds) to download.
   - Move the downloaded files to folders according to their prefix.
   - Save the processed files in downloaded_files.txt.

---------------------------------------------------
📝 IMPORTANT NOTE ABOUT DOWNLOAD ERRORS:
---------------------------------------------------
If a file was downloaded incorrectly or you want to download it again,
you can open the ‘downloaded_files.txt’ file and delete the line
containing the name of that file.

When you run the program again, it will search for and process that file again.

Please also note that it will only download files if
the Google account has a GitHub session with read permissions.
