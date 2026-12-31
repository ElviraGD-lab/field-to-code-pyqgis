---
title: "The history on GitHub"
---

## Where we left off

The tool folder `linereach` has become a repository: its history holds two commits. But the whole history lies in one folder, `.git`, on one computer. If the disk fails, both the files and the history are lost. And there is no way to show it to anyone.

The files and places of the lesson. One name is new, and that is what we will call it until the end of the book:

| File or place | What we call it | What it is |
|---|---|---|
| `linereach` | **tool folder** | the repository on our computer |
| `README.md` | **tool description** | the first page of the tool folder |
| the repository `linereach` on GitHub | **repository on GitHub** | new: a copy of the history on the GitHub server |

## Preparation: two commits and a clean folder

We open VS Code, in it the tool folder (**File → Open Folder…**, `linereach`) and the terminal (**View → Terminal**). We ask for the history:

```bash
git log --oneline
```

```
53e3c98 (HEAD -> main) Add README
66d5680 Add specification, assumptions, checks, data register and settings
```

The commit numbers are different on every computer. What matters is that there are two lines and the first has `(HEAD -> main)`.

```bash
git status
```

```
On branch main
nothing to commit, working tree clean
```

**If instead we get `fatal: not a git repository`**, the folder is not a repository yet. First we do `git init`, the ignore file `.gitignore`, the first commit and the commit with the tool description, and then come back here.

**If `git status` shows changed files**, we deal with them first: `git diff`, then a commit or `git restore`.

## What we want to know

We want the history of the tool to be kept not only on our computer. For this a repository is given a second copy on a server, and after every commit the new work is sent there.

The server will be GitHub. It is a website where git repositories are kept. Today we create an empty repository there, link the tool folder to it and send the history. No new code appears today, neither in the core nor in the QGIS layer.

The check of the lesson:
- `git status` says that our branch matches the branch on GitHub;
- the repository page in the browser shows the same files and the same commit numbers as ours;
- a new commit reaches GitHub with one command.

## Data for this lesson

There are no new data today. We work with the tool folder.

## The picture of the lesson: two repositories and one command

```
our computer                              GitHub

tool folder  linereach                    repository  linereach
  .git: the history                         the same history
  branch  main                              branch  main

        |------------ git push ------------>|
              sends the new commits

the name of the GitHub copy in our repository:  origin
its branch, as our git remembers it:            origin/main
```

- There are two repositories, and both are complete: each holds the whole history.
- In ours, GitHub is recorded under a short name. By custom this name is `origin` [2].
- `git push` sends to GitHub the commits that are not there yet [2].
- Our git remembers which commit the branch on GitHub stands at. This memory is called `origin/main`.

We still work on our own computer. GitHub receives finished commits.

Then building block by building block: the account, the empty repository, the link, the first push, the working cycle.

## Building block 1. An account on GitHub

We open <https://github.com> in the browser and create an account: **Sign up**. A free one is enough.

Straight away, one setting, about the email address. Every one of our commits records an address, and after a push it will be on GitHub. So as not to show a personal mailbox, GitHub provides a service address. We click our picture at the top right, then **Settings**, in the side menu **Emails**, and turn on **Keep my email addresses private** [3]. GitHub shows the service address in the same place.

We write this address into the git settings. What stands in the quotes below is a pattern, not a ready value: `name@users.noreply.github.com` is replaced by the service address that GitHub showed us on the **Emails** page. First we ask what is recorded now: `git config --global user.email`. If it is already the service address, we skip the command. If it is another address, which the other repositories need, we leave the general record alone: in the tool folder we run the same command without `--global`, and the service address will apply only in this repository.

```bash
git config --global user.email "name@users.noreply.github.com"
```

The new address will go into the next commits. The two commits already made keep the old one: a commit cannot be corrected without changing its number. If the old one was the sample address `name@example.com`, it reveals nothing: these two commits will simply not be linked to our account. If it was a personal address, after the push it will be on GitHub. While the repository is private, only we can see these commits; this is worth remembering before it is made public.

The same **Emails** page has a neighbouring setting, **Block command line pushes that expose my email**. When it is on, GitHub looks at the most recent commit on every push and refuses the push if that commit carries the address we have hidden in the account [9]. This setting does not affect the sample address `name@example.com`: it is not ours. But if the most recent commit was made with a personal address that we have hidden, we turn the setting off for the first push. It can be turned on later, once the most recent commit carries the service address.

## Building block 2. An empty repository on GitHub

We open the page for creating a repository: <https://github.com/new>. It is called **Create a new repository**.

```{figure} ../images/ch04-06-new-repository.png
:alt: The Create a new repository page on GitHub: the repository name, the visibility and the three additions switched off
:width: 80%

The **Create a new repository** page on GitHub: the repository name, the visibility and the three additions switched off.
```

We fill it in:

| Field | What we set | Why |
|---|---|---|
| **Repository name** | `linereach` | the same name as the tool folder |
| **Choose visibility** | **Private** instead of **Public** | for now only we can see the repository |
| **Add README** | we leave it **Off** | we have our own tool description |
| **Add .gitignore** | we leave **No .gitignore** | we have our own ignore file |
| **Add license** | we leave **No license** | we will add the licence file ourselves |

We touch nothing else and press **Create repository**.

**Why the repository is empty.** If GitHub itself puts a README there, a commit appears on the server that we do not have. The histories diverge, and the first push fails [1].

**Why private.** In a public repository anyone can see all the files and the whole history. An open tool needs a licence file: without it ordinary copyright applies, and nobody may copy or distribute the code [8]. The licence of the tool has been chosen: GPL version 2 or later (GPL-2.0-or-later). But the file `LICENSE` is not in the repository yet, so for now it is private. It can be made public later, in the settings.

After the repository is created, GitHub shows a page with its address [1]. We need the address that starts with `https://` and ends in `.git`:

```
https://github.com/<name>/linereach.git
```

In place of `<name>` there is the account name. We copy the address.

## Building block 3. The link: `git remote add`

First we try to push without setting anything up:

```bash
git push
```

```
fatal: No configured push destination.
Either specify the URL from the command-line or configure a remote repository using

    git remote add <name> <url>

and then push using the remote name

    git push <name>
```

Git does not know where to send, and suggests the command itself. The list of servers it knows is empty:

```bash
git remote -v
```

There is no answer. We add GitHub under the name `origin`, pasting in our own address:

```bash
git remote add origin https://github.com/<name>/linereach.git
```

```bash
git remote -v
```

```
origin	https://github.com/<name>/linereach.git (fetch)
origin	https://github.com/<name>/linereach.git (push)
```

There are two lines: the address to take from (`fetch`) and the address to send to (`push`). For us they are the same.

**In short:** `git remote add` sends nothing. It only records an address in our repository under a short name.

## Building block 4. The first push: `git push -u`

```bash
git push
```

```
fatal: The current branch main has no upstream branch.
To push the current branch and set the remote as upstream, use

    git push --set-upstream origin main

To have this happen automatically for branches without a tracking
upstream, see 'push.autoSetupRemote' in 'git help config'.
```

Git now knows the address. But it does not know which branch on GitHub our `main` is linked to. The first time, this is said explicitly. The short form of `--set-upstream` is `-u`:

```bash
git push -u origin main
```

It reads: send the branch `main` to `origin` and remember this link.

The first time, VS Code asks us to sign in to GitHub: a browser opens, we confirm the sign-in and return to VS Code [4]. If a sign-in was already made on this computer, the window does not appear: that is how it was for us [6].

```
Enumerating objects: 15, done.
Counting objects: 100% (15/15), done.
Delta compression using up to 16 threads
Compressing objects: 100% (14/14), done.
Writing objects: 100% (15/15), 8.43 KiB | 8.43 MiB/s, done.
Total 15 (delta 2), reused 0 (delta 0), pack-reused 0 (from 0)
To https://github.com/<name>/linereach.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
```

We read the last three lines; the rest is the count of packed data:

| Line | What it means |
|---|---|
| `To https://github.com/…` | where it was sent |
| `* [new branch]      main -> main` | a branch `main` was created on GitHub from our `main` |
| `branch 'main' set up to track 'origin/main'` | the link is remembered: from now on `git push` is enough |

The numbers in the first lines are different on every computer [6]. Messages from the server itself are shown by git with the mark `remote:` at the start of the line. When pushing to GitHub such lines may appear among the others; this is not an error.

## Building block 5. What has changed on our side

```bash
git status
```

```
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
```

A new line has appeared: our branch matches `origin/main`.

```bash
git log --oneline
```

```
53e3c98 (HEAD -> main, origin/main) Add README
66d5680 Add specification, assumptions, checks, data register and settings
```

In the brackets there are now two marks on one commit: `HEAD -> main` – where we stand, `origin/main` – where GitHub stands. Both are on the last commit: the copies are the same.

## Building block 6. The working cycle: commit, then push

We make a real change. The tool description says only that the tool is under construction. We add what is already ready. We open `README.md` and add at the end:

```markdown

## Status

The documents and the settings are ready. The code is being written: see `docs/ROADMAP.md`.
```

We save and go round the cycle: what has changed, in which lines, into the staging area, into the history.

```bash
git status
```

```
On branch main
Your branch is up to date with 'origin/main'.

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   README.md

no changes added to commit (use "git add" and/or "git commit -a")
```

```bash
git diff
```

```
diff --git a/README.md b/README.md
index 3d43fda..0c38764 100644
--- a/README.md
+++ b/README.md
@@ -13,3 +13,7 @@ The tool is under construction. What it must do is written in `docs/SPEC.md`, an
 | `docs/DATA.md` | data register |
 | `config/distance_bands.csv` | distance bands |
 | `config/road_speeds.csv` | road speeds |
+
+## Status
+
+The documents and the settings are ready. The code is being written: see `docs/ROADMAP.md`.
```

Four lines with a plus, none with a minus: we only added.

```bash
git add README.md
```

```bash
git commit -m "Add status to README"
```

```
[main 092d5ad] Add status to README
 1 file changed, 4 insertions(+)
```

The commit is made. Where is it now?

```bash
git status
```

```
On branch main
Your branch is ahead of 'origin/main' by 1 commit.
  (use "git push" to publish your local commits)

nothing to commit, working tree clean
```

`ahead of 'origin/main' by 1 commit`: we are one commit ahead of GitHub. The history shows the same:

```bash
git log --oneline
```

```
092d5ad (HEAD -> main) Add status to README
53e3c98 (origin/main) Add README
66d5680 Add specification, assumptions, checks, data register and settings
```

The marks have parted: we are on the new commit, GitHub on the previous one.

**In short:** a commit stays on our computer until we push it.

We push, now with the short command:

```bash
git push
```

```
Enumerating objects: 5, done.
Counting objects: 100% (5/5), done.
Delta compression using up to 16 threads
Compressing objects: 100% (3/3), done.
Writing objects: 100% (3/3), 418 bytes | 418.00 KiB/s, done.
Total 3 (delta 2), reused 0 (delta 0), pack-reused 0 (from 0)
To https://github.com/<name>/linereach.git
   53e3c98..092d5ad  main -> main
```

The last line: the branch on GitHub has been moved from commit `53e3c98` to `092d5ad`.

```bash
git log --oneline
```

```
092d5ad (HEAD -> main, origin/main) Add status to README
53e3c98 Add README
66d5680 Add specification, assumptions, checks, data register and settings
```

The marks are together again.

| | Before `git push` | After `git push` |
|---|---|---|
| `git status` | `ahead of 'origin/main' by 1 commit` | `up to date with 'origin/main'` |
| the mark `origin/main` | on the previous commit | on the new one, next to `HEAD -> main` |
| the commit on GitHub | no | yes |

The working cycle has gained a fifth step:

| Step | Command | Question |
|---|---|---|
| 1 | `git status` | what has changed? |
| 2 | `git diff` | in which lines? |
| 3 | `git add <file>` | what will go into the entry? |
| 4 | `git commit -m "…"` | record it, with an explanation |
| 5 | `git push` | send it to GitHub |

## Checking the result a second way

**In the browser.** We open the repository page: `https://github.com/<name>/linereach`. We look at three things.

- The list of files: `.gitignore`, `CHECKS.md`, `README.md`, the folders `config` and `docs`. There is no `.DS_Store` file.
- Below the list, GitHub shows the tool description as a formatted page, with the table and the new **Status** section.
- At the right, above the list of files, stands the number of commits, for us `3 Commits`. We click it and compare the numbers with the answer of `git log --oneline`: the same three, in the same order.

Ours today has five rows in the list and `3 Commits`, and next to the repository name stands the mark **Private**.

**An empty push.** If there is nothing to send, git says so:

```bash
git push
```

```
Everything up-to-date
```

## Did you know

Git is a distributed system: everyone who works with a repository has not just the latest snapshot of the files but the whole history. So if the server is lost, the repository can be restored from any computer that has a copy of it [5]. Our GitHub is not the "main" store but a second complete copy.

## Programmer's secrets

**A commit is ours, a push is for everyone.** Until a commit is pushed, only we can see it. Once a commit is made, it is pushed.

**`git status` also speaks about GitHub.** The line `ahead of 'origin/main'` means there are commits not yet pushed.

**An empty repository on GitHub is really empty.** No README, `.gitignore` or licence from GitHub: otherwise the histories diverge from the first step.

**Before the first push, `git remote -v`.** We check the address with our own eyes: the account name, the repository name, `.git` at the end.

**What cannot be published is never committed.** What has been pushed stays in the history, even if the file is removed later.

## New terms

| Term | What it means |
|---|---|
| GitHub | a website where git repositories are kept |
| remote | a copy of the repository somewhere else, recorded in ours under a short name |
| `origin` | the usual name for the main such copy |
| `git remote add` | record the address of a copy under a name |
| `git remote -v` | show the recorded addresses |
| `git push` | send to the server the commits that are not there |
| `-u` (`--set-upstream`) | remember which branch on the server ours is linked to |
| `origin/main` | where the branch `main` stands on GitHub, as our git remembers it |
| ahead | in front: we have commits that the server does not |
| Private / Public | only we can see a private repository; everyone can see a public one |

## If something goes wrong

**The link is already recorded:**

```
error: remote origin already exists.
```

`git remote add origin` was run twice. We look at `git remote -v`: if the address is right, there is nothing to do.

**The branch is not called `main`:**

```
error: src refspec main does not match any
```

The command of the lesson pushes the branch `main`, and we have no branch of that name: ours is called something else, for example `master`. The name of our branch is in the first line of `git status`, after the words `On branch`. That is the name we put into the command instead of `main`, for example `git push -u origin master`. From here on, the answers of git will show that name where the lesson shows `main` and `origin/main`.

**A typo in the address, or no access:**

```
remote: Repository not found.
fatal: repository 'https://github.com/…/' not found
```

We compare the address in `git remote -v` with the address on the repository page. For a private repository the same message comes if we are signed in with the wrong account.

**GitHub refused the first push** – a message with the word `rejected`. This happens if the repository on GitHub was not created empty: it already has a commit that we do not [2]. The simplest thing is to create a new empty repository and record its address.

**GitHub refused the push and warns that it would expose a personal email address.** The setting **Block command line pushes that expose my email** is on, on the **Emails** page, and the most recent commit was made with the address we have hidden in the account [9]. We turn it off, repeat the push and turn it on again once the most recent commit carries the service address.

**No sign-in window appeared, and the terminal asks for a user name and password.** The account password does not work here [7]. We close the prompt with **Ctrl+C** (on macOS this is also the **Control** key, not **Cmd**) and push not with the command but from VS Code itself: in the **Source Control** panel we open the **More Actions** menu (the button with three dots) and choose **Push**. VS Code asks us to sign in to GitHub through the browser, and if the branch is not yet linked to a branch on GitHub, it first offers to publish it: we agree [4]. If this does not help either, there remains the way for the terminal: what is entered at the password prompt is not the password but a personal access token; how to create one is described in the GitHub documentation [7].

## Your data

Set up a repository on GitHub for any folder of your own that is already under git. Before the first push, go through the list from `git ls-files` and ask of each file: can it be shown? Data obtained on request, passwords and keys never go into a repository, not even a private one. Our workspace `linereach_lena` is not pushed to GitHub.

## Three questions to think about

1. How do `git commit` and `git push` differ?

:::{dropdown} Answer
`git commit` records the changes in the history on our computer. `git push` sends to GitHub the commits that are not there yet. Between the two, the commit exists only on our computer: `git status` meanwhile says `ahead of 'origin/main'`.
:::

2. What is `origin/main`, and why can this mark fall behind `HEAD -> main`?

:::{dropdown} Answer
`origin/main` is the place of the branch `main` on GitHub, as our git remembers it. When we make a commit, our branch moves ahead, while nothing changes on GitHub, and the mark stays on the previous commit. After `git push` both marks are on one commit again.
:::

3. Why did we create the repository on GitHub empty and private?

:::{dropdown} Answer
Empty, so that no commit appears on the server that we do not have: then the histories diverge and the first push fails. Private, because the repository does not have the licence file yet, and a public repository shows everyone all the files and the whole history.
:::

## Three exercises

1. Add the line `*.pyc` to the ignore file `.gitignore`, make a commit and push it. Before pushing, look at what `git status` says.

:::{dropdown} Answer
After the edit and saving:

```bash
git add .gitignore
```

```bash
git commit -m "Ignore compiled Python files"
```

```bash
git status
```

The second line of the answer will be `Your branch is ahead of 'origin/main' by 1 commit.`

```bash
git push
```

After the push `git status` again says `Your branch is up to date with 'origin/main'.` The asterisk in the pattern `*.pyc` means "any name": git will not notice files with the extension `.pyc`, which Python creates next to modules.
:::

2. In the Python console in QGIS: write a function `minutes(distance_km, speed_kmh)` that returns the travel time in minutes, and work out 20 km at 50 km/h.

:::{dropdown} Answer
```python
def minutes(distance_km: float, speed_kmh: float) -> float:
    return distance_km / speed_kmh * 60
```

The definition of the function takes two lines: after the second we press **Enter** once more, on an empty line.

```python
minutes(20, 50)
```

```
24.0
```

Distance divided by speed gives hours, and multiplying by 60 gives minutes.
:::

3. In the Python console in QGIS: there is a dictionary `commits = {"66d5680": 8, "53e3c98": 1, "092d5ad": 1}` – the commit number and the number of files changed. Count how many commits changed exactly one file.

:::{dropdown} Answer
```python
commits = {"66d5680": 8, "53e3c98": 1, "092d5ad": 1}
```

```python
sum([files == 1 for files in commits.values()])
```

```
2
```

`values()` gives the values of the dictionary. We compare each value with 1 and get a list of `True` and `False`. The function `sum` adds it up: `True` counts as 1, `False` as 0.
:::

## Notes and sources

1. GitHub Docs, "Adding locally hosted code to GitHub": a new repository without a README, licence or `.gitignore`; `git remote add origin`, `git remote -v`, `git push -u origin main`. <https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github> (accessed 13.12.2026).
2. Pro Git, "Git Basics — Working with Remotes". <https://git-scm.com/book/en/v2/Git-Basics-Working-with-Remotes> (accessed 13.12.2026).
3. GitHub Docs, "Setting your commit email address". <https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-personal-account-on-github/managing-email-preferences/setting-your-commit-email-address> (accessed 13.12.2026).
4. Visual Studio Code, "Working with GitHub in VS Code": signing in to GitHub through the browser; "Working with repositories and remotes": **More Actions** → **Push** in the **Source Control** panel, publishing a branch that has no link yet. <https://code.visualstudio.com/docs/sourcecontrol/github> (accessed 13.12.2026); <https://code.visualstudio.com/docs/sourcecontrol/repos-remotes> (accessed 27.12.2026).
5. Pro Git, "Getting Started — About Version Control". <https://git-scm.com/book/en/v2/Getting-Started-About-Version-Control> (accessed 13.12.2026).
6. The git commands and answers were obtained by us on 13.12.2026: git 2.50.1 (Apple Git-155), macOS, VS Code 1.139.1. In the line `To …` the address of our repository is replaced by the general form of the address. Our GitHub account and the sign-in from VS Code had been set up earlier, so the steps for a new account (the **Emails** page, the first sign-in from VS Code, the prompt for a user name and password in the terminal) are described from the documentation [3], [4], [7], [9], and we have not walked through them on a new account.
7. GitHub Docs, "About remote repositories": when working with an HTTPS address, what is entered at the password prompt is not the account password but a personal access token; "Managing your personal access tokens": how to create one. <https://docs.github.com/en/get-started/git-basics/about-remote-repositories> (accessed 14.12.2026); <https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens> (accessed 27.12.2026).
8. GitHub Docs, "Licensing a repository": without a licence ordinary copyright applies, and nobody may copy or distribute the code or make derivative works from it. <https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository> (accessed 14.12.2026).
9. GitHub Docs, "Blocking command line pushes that expose your personal email address": with the setting on, GitHub checks the most recent commit on every push and refuses the push if the author address in it is a private address of the account. <https://docs.github.com/en/account-and-profile/how-tos/email-preferences/blocking-command-line-pushes-that-expose-your-personal-email-address> (accessed 27.12.2026).
