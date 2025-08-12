We extract the text from each PDF in the data folder using PyPDF2. We then match text against the regex patterns defined in config.json. That allow us to customize which fields are extracted without having the code.



The extracted data is then saved in JSON format. While we could have chosen XML or CSV, I went with JSON simply because it will make it easier to integrate this project with an API-based project that Im already planning.



If a PDF is corrupted or unreadable, the program uses a fail-fast + error logging mechanism that stops processing the faulty file immediately and logs the error details in a separate folder, making it easy to identify and troubleshoot any issues without manually checking. The program can be run either through the CLI or by simply double-clicking the script.

