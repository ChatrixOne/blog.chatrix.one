---
title:       "Meet Markdown"
date:        2021-04-30
lastmod:     2026-12-26
description: "A complete guide to Markdown formatting: from headings and lists to tables, code and diagrams."
tags:        ["documents", "markdown", "guide"]
image:       "/images/posts/meet_markdown/card.jpg"
math:        true
---

Markdown is a text formatting language. Thanks to it, your notes always look perfectly structured and easy on the eye. As long as you follow a few basic rules, you can produce great-looking documentation without much effort. A big advantage of writing in Markdown is that you do not need any specialised software. A plain text editor is all you need. Yes, even Notepad is enough!

I will show each formatting option as code first, then the result it produces.

Every code example has a **Copy** button, so you can paste it into your own notes and try it.

## Cheat sheet

| You want | You write |
| -------- | --------- |
| Heading | `## Heading` |
| Bold | `**text**` |
| Italic | `*text*` |
| Strikethrough | `~~text~~` |
| New paragraph | an empty line |
| New line in the same paragraph | `\` at the end of the line |
| List | `- item` |
| Numbered list | `1. item` |
| Task list | `- [ ] task` |
| Quote | `> text` |
| Link | `[text](https://example.com)` |
| Image | `![description](picture.png)` |
| Code inside a sentence | `` `code` `` |
| Code block | ```` ``` ```` on the line above and on the line below |
| Horizontal line | `---` with an empty line above it |
| Footnote | `text[^1]`, and below it `[^1]: explanation` |
| A visible special character | `\*` |

## Headings

```markdown
# Heading 1
## Heading 2
### Heading 3
#### Heading 4
##### Heading 5
###### Heading 6
```

A single `#` is the title of the whole document, so use it only once. On this page it is the title at the very top. The other levels look like this:

## Heading 2

### Heading 3

#### Heading 4

##### Heading 5

###### Heading 6

## New lines and paragraphs

This surprises almost every beginner: pressing Enter once does not start a new line. Most programs join the two lines into one.

```markdown
The quick brown fox
jumps over the lazy dog.
```

The quick brown fox
jumps over the lazy dog.

For a new paragraph, leave an empty line. For a new line in the same paragraph, put `\` at the end of the line.

```markdown
The quick brown fox\
jumps over the lazy dog.

This is a new paragraph.
```

The quick brown fox\
jumps over the lazy dog.

This is a new paragraph.

Two spaces at the end of the line do the same as `\`, but you cannot see them, so they are easy to delete by accident. Some programs, Joplin for example, start a new line after a single Enter. Do not rely on it: in another program the same text will look different.

## Text Styles

> For the examples here I will use the sentence: *The quick brown fox jumps over the lazy dog*. It is a pangram, a sentence that contains every letter of the English alphabet.

```markdown
### Bold

**The quick brown fox jumps over the lazy dog.**

__The quick brown fox jumps over the lazy dog.__

### Italic

*The quick brown fox jumps over the lazy dog.*

_The quick brown fox jumps over the lazy dog._

### Bold and italic

***The quick brown fox jumps over the lazy dog.***

___The quick brown fox jumps over the lazy dog.___
```

### Bold

**The quick brown fox jumps over the lazy dog.**

__The quick brown fox jumps over the lazy dog.__

### Italic

*The quick brown fox jumps over the lazy dog.*

_The quick brown fox jumps over the lazy dog._

### Bold and italic

***The quick brown fox jumps over the lazy dog.***

___The quick brown fox jumps over the lazy dog.___

## Blockquote

```markdown
> The quick brown fox jumps over the lazy dog.
> The quick brown fox jumps over the lazy dog.
>
> The quick brown fox jumps over the lazy dog.
>
> The quick brown fox jumps over the lazy dog.
> The quick brown fox jumps over the lazy dog.
>> The quick brown fox jumps over the lazy dog.
>>> The quick brown fox jumps over the lazy dog.
```

> The quick brown fox jumps over the lazy dog.
> The quick brown fox jumps over the lazy dog.
>
> The quick brown fox jumps over the lazy dog.
>
> The quick brown fox jumps over the lazy dog.
> The quick brown fox jumps over the lazy dog.
>> The quick brown fox jumps over the lazy dog.
>>> The quick brown fox jumps over the lazy dog.

## Showing special characters

Characters such as `*`, `_` and `#` are used for formatting. To show one of them in your text, put `\` in front of it.

```markdown
\*This text is not italic.\*

\# This is not a heading.
```

\*This text is not italic.\*

\# This is not a heading.

Nothing is formatted inside backticks either, so `**text**` keeps its asterisks.

## Strikethrough

```markdown
Strikethrough text

~~The quick brown fox jumps over the lazy dog.~~
```

Strikethrough text

~~The quick brown fox jumps over the lazy dog.~~

## Superscript

```markdown
2<sup>53</sup> - 1 and -2<sup>53</sup> + 1
```

2<sup>53</sup> - 1 and -2<sup>53</sup> + 1

## Subscript

```markdown
Subscript text

<sub>The quick brown fox jumps over the lazy dog.</sub>
```

Subscript text
<sub>The quick brown fox jumps over the lazy dog.</sub>

## Tables

```markdown
| Default | Left aligned | Centered | Right aligned |
| ------- |:-------------|:--------:|--------------:|
| 9999999999 | 9999999999 | 9999999999 | 9999999999 |
| 999999999  | 999999999  | 999999999  | 999999999  |
| 99999999   | 99999999   | 99999999   | 99999999   |
| 9999999    | 9999999    | 9999999    | 9999999    |
```

| Default | Left aligned | Centered | Right aligned |
| ------- |:-------------|:--------:|--------------:|
| 9999999999 | 9999999999 | 9999999999 | 9999999999 |
| 999999999  | 999999999  | 999999999  | 999999999  |
| 99999999   | 99999999   | 99999999   | 99999999   |
| 9999999    | 9999999    | 9999999    | 9999999    |

## Links

```markdown
[Chatrix.One - Documentation](https://docs.chatrix.one)
```

[Chatrix.One - Documentation](https://docs.chatrix.one)

### Link to a section of the same page

Every heading gets its own address. It starts with `#`, followed by the text of the heading in lower case, with hyphens instead of spaces and without punctuation. This is how you make a table of contents for a long document.

```markdown
- [Tables](#tables)
- [Text Styles](#text-styles)
```

- [Tables](#tables)
- [Text Styles](#text-styles)

## Email addresses

```markdown
<justin.tester@nonexistent.mail>
```

<justin.tester@nonexistent.mail>

## Images

### From a URL

```markdown
![Remote-Location](https://blog.chatrix.one/images/posts/chatrix-logo.svg)
```

![Remote-Location](https://blog.chatrix.one/images/posts/chatrix-logo.svg)
*The image is loaded and displayed from the given URL.*

### Local

```markdown
![Chat with Maria in Chatrix.One](/images/posts/meet_markdown/chat-en.webp)
```

<div style="max-width: 260px; margin: 0 auto;">

![Chat with Maria in Chatrix.One](/images/posts/meet_markdown/chat-en.webp)

</div>

<p style="text-align: center;"><em>The image is loaded and displayed from local storage.</em></p>

### Size and position

Markdown cannot set the size of an image or center it. To make an image look like the one above, use a little HTML:

```html
<p align="center"><img src="picture.png" width="260" alt="Description"></p>
```

This works on GitHub too. Some programs do not allow HTML, and there the image will look different.

## Lists

```markdown
1. One
2. Two
3. Three
```

1. One
2. Two
3. Three

```markdown
1. First level
     1. Second level
         - Third level
             - Fourth level
2. First level
     1. Second level
3. First level
     1. Second level
```

1. First level
     1. Second level
         - Third level
             - Fourth level
2. First level
     1. Second level
3. First level
     1. Second level

```markdown
* 1
* 2
* 3

+ 1
+ 2
+ 3

- 1
- 2
- 3
```

* 1
* 2
* 3

+ 1
+ 2
+ 3

- 1
- 2
- 3

```markdown
- First level
     - Second level
         - Third level
             - Fourth level
- First level
     - Second level
- First level
     - Second level
```

- First level
  - Second level
    - Third level
      - Fourth level
- First level
  - Second level
- First level
  - Second level

```markdown
- [x] Cherries 1kg
- [ ] Baklava 250g
- [ ] Pay phone bill
```

- [x] Cherries 1kg
- [ ] Baklava 250g
- [ ] Pay phone bill

## Keyboard keys

```markdown
<kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>P</kbd>
```

<kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>P</kbd>

```markdown
<kbd> <br> Ctrl + Shift + P <br> </kbd>
```

<kbd> <br> Ctrl + Shift + P <br> </kbd>

## Horizontal lines

```markdown
Option one

___

Option two

***

Option three

---
```

Option one

___

Option two

***

Option three

---

Whichever option you choose, the result is the same.

## Footnotes

```markdown
Chatrix.One is a server offering communication based on the XMPP[^1] protocol.
The communication is encrypted[^2] using OMEMO[^3].

[^1]: XMPP - Extensible Messaging and Presence Protocol;
[^2]: Only the people in the chat can read the messages;
[^3]: OMEMO is a method of end-to-end encryption for several devices at once;
```

Chatrix.One is a server offering communication based on the XMPP[^1] protocol. The communication is encrypted[^2] using OMEMO[^3].

[^1]: XMPP - Extensible Messaging and Presence Protocol;
[^2]: Only the people in the chat can read the messages;
[^3]: OMEMO is a method of end-to-end encryption for several devices at once;

> Wherever you place the footnote description in the editor, it will always be rendered at the very bottom of the document.

## Embedding code

````markdown
```python
# Brute force with a try-except block (Python 3+)
try:
    with open('/path/to/file', 'r') as fh:
        pass
except FileNotFoundError:
    pass

# Leverage the OS package (possible race condition)
import os
exists = os.path.isfile('/path/to/file')

# Wrap the path in an object for enhanced functionality
from pathlib import Path
config = Path('/path/to/file')
if config.is_file():
    pass
```
````

```python
# Brute force with a try-except block (Python 3+)
try:
    with open('/path/to/file', 'r') as fh:
        pass
except FileNotFoundError:
    pass

# Leverage the OS package (possible race condition)
import os
exists = os.path.isfile('/path/to/file')

# Wrap the path in an object for enhanced functionality
from pathlib import Path
config = Path('/path/to/file')
if config.is_file():
    pass
```

### Code that contains backticks

How do you show the three backticks themselves? Put four backticks around the example instead of three. The examples in this article are made the same way.

`````markdown
````markdown
```python
print("Hello")
```
````
`````

````markdown
```python
print("Hello")
```
````

## Terminal commands

```markdown
`cat /etc/os-release`
```

`cat /etc/os-release`

## Diagrams

````markdown
```mermaid
pie
"Fats" : 60
"Proteins" : 30
"Carbohydrates" : 10
```
````

```mermaid
pie
"Fats" : 60
"Proteins" : 30
"Carbohydrates" : 10
```

## Flowchart

````markdown
```mermaid
graph LR
    A[Rectangle] -- Text above arrow --> B((Circle))
    A --> C(Rounded rectangle)
    B --> D{Diamond}
    C --> D
```
````

```mermaid
graph LR
    A[Rectangle] -- Text above arrow --> B((Circle))
    A --> C(Rounded rectangle)
    B --> D{Diamond}
    C --> D
```

## Mathematical expressions

```markdown
Inline mathematical expression $x = {-b \pm \sqrt{b^2-4ac} \over 2a}$
```

Inline mathematical expression $x = {-b \pm \sqrt{b^2-4ac} \over 2a}$

```markdown
$$
x = {-b \pm \sqrt{b^2-4ac} \over 2a}
$$
```

$$
x = {-b \pm \sqrt{b^2-4ac} \over 2a}
$$

## Hidden text

This is useful for long lists and for answers to questions. The reader opens the text with a click.

```markdown
<details>
<summary>Show the answer</summary>

The hidden text can use **Markdown** too.

</details>
```

<details>
<summary>Show the answer</summary>

The hidden text can use **Markdown** too.

</details>

The empty lines around the hidden text matter. Without them, the Markdown inside is not formatted.

## Common mistakes

- **No space after the sign.** `#Heading` stays plain text, `# Heading` becomes a heading. It is the same with lists: `-item` is not a list.
- **No empty line before a list or a table.** Some programs join them with the text above.
- **`---` directly under a line of text.** Instead of a horizontal line, the text becomes a heading. Leave an empty line between them.

## Where it works

Tables, footnotes, task lists, strikethrough, diagrams and mathematical expressions are extensions of the original Markdown, so not every program shows them. Here are three popular ones that do:

| | GitHub | Joplin | Obsidian |
| --- |:---:|:---:|:---:|
| Tables, task lists, strikethrough | yes | yes | yes |
| Footnotes | yes, except in wikis | yes | yes |
| Mermaid diagrams | yes | yes | yes |
| Mathematical expressions | yes | yes | yes |
| Highlighting with `==text==` | no | yes | yes |
| A single Enter starts a new line | only in comments | yes | depends on the settings |

This is far from everything Markdown can do, but with this knowledge you can already do a lot. The examples above are more than enough to create perfectly organised documentation.
