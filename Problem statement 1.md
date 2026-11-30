# Problem statement 1

GitHub repository: [AI-Secruity-Engineer-Trainee-Problem-statement-solution](https://github.com/noobed-max/AI-Secruity-Engineer-Trainee-Problem-statement-solution)

I kept this as three simple Python tasks. These are the assumptions I made and the flow of each script.

## 1. Books

```text
Create/open SQLite database -> Create books table -> Request books API
-> Parse JSON -> Insert/update books -> Save -> Query books -> Print in terminal
```

I used the already hosted [Open Library API](https://openlibrary.org/dev/docs/api/search) and fetched 10 books. I treated publication year as the first publication year returned by the API.

The API provider was not specified, so I went with Open Library. In another setup, the data could be in S3, and we would need to fetch the file from there instead.

For displaying the data, I assumed terminal output was enough. We could also build our own API to let other applications retrieve the saved books, or show them on a webpage. Since neither was asked for, I just queried SQLite and printed the books in the terminal.

## 2. Student scores

```text
Request 50 student records -> Parse JSON -> Calculate subject averages
-> Print subject and overall averages -> Create bar chart -> Save scores.png
```

I used 50 records from a [synthetic student dataset](https://huggingface.co/datasets/Hanny16/student-performance). The averages are for this sample only. The chart compares the average Math, Reading and Science scores.

## 3. CSV import

```text
download.py: Request CSV -> Save users.csv

main.py: Check CSV exists -> Create/open SQLite database -> Create users table
-> Read CSV -> Combine names -> Insert/update users -> Save -> Print count and first 5 users
```

I used [Datablist's 100 fake user records](https://github.com/datablist/sample-csv-files#people-csv-samples). Run the downloader before the importer. The user ID is the primary key, so running the import again updates existing users without adding duplicates.

## 4. Send a link to the most complex Python code you have written

[Agent-Hire code on GitHub](https://github.com/Qilun-ai/Agent-Hire/blob/4235d37431a4b8fbab3150e24d4e52272faae5ee/services/careers-scraper/src/career_scraper/discovery.py)

## 5. Send a link to the most complex database code you have written

GalaxyHire was a project I planned before Agent-Hire. I’ve since scrapped it.

[GalaxyHire database code on GitHub](https://github.com/noobed-max/GalaxyHire/blob/7e186fa3725860a44febf8988bddb01e1b31d9c3/apps/api/data/graph/connection.py)
