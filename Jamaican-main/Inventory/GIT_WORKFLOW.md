# Working with Your Remote Repository (GitHub)

This guide explains how to work with your code now that it is linked to GitHub.

## 1. Saving Your Changes (Pushing)
When you have made changes to your code locally and want to save them to GitHub:

1.  **Stage the changes** (prepare them for saving):
    ```bash
    git add .
    ```
2.  **Commit the changes** (save a snapshot with a message):
    ```bash
    git commit -m "Description of what you changed"
    ```
3.  **Push to Remote** (upload to GitHub):
    ```bash
    git push
    ```

## 2. Working on a Different Computer (Cloning)
To start working on this project on a *new* or *different* computer:

1.  **Clone the repository** (download it):
    ```bash
    git clone https://github.com/DevLourence/Innovative.git
    ```
2.  **Navigate into the folder**:
    ```bash
    cd Innovative
    ```
3.  **Install dependencies** (if needed):
    ```bash
    pip install -r Inventory/requirements.txt
    ```

## 3. Getting Updates (Pulling)
If you (or a teammate) pushed changes from a different computer, you need to download them to your current one:

1.  **Pull changes**:
    ```bash
    git pull
    ```

## Common Scenarios

### "I want to save my work for the day"
Run:
```bash
git add .
git commit -m "Daily progress"
git push
```

### "I'm starting safely on a new machine"
Run:
```bash
git clone https://github.com/DevLourence/Innovative.git
```
