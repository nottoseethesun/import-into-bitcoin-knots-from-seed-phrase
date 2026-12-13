# The README Banner's Caption in Quenya

The banner at the top of this repo's README gives its caption twice, in
English and in Quenya, an Elvish language of J. R. R. Tolkien's, and the
link beneath the caption opens a page that plays a spoken reading of the
Quenya. This folder holds the files the Quenya, its reading and that page
are made from. This doc says why the language is Quenya, what each file
holds, and how the caption is changed.

## Why Quenya

The picture is of Manwë, King of the Valar, on his mountain in Valinor,
and Quenya is the tongue of Valinor. The caption's names show it: Manwë,
the Valar, Taniquetil, Ilúvatar, Eru and Aman are Quenya, and Númenor is
a short form of the Quenya Númenórë. Two of its names are in Adûnaic, the
tongue of Númenor: Ar-Pharazôn and Akallabêth. The Quenya gives each its
Quenya name, Tar-Calion and Atalantë, with the Adûnaic one after it in
round brackets.

Every word of the Quenya is Tolkien's own, of his later Quenya or of its
form of the 1930s and 1940s. No reader who knows Quenya has checked the
text: each word is in the record with its source, and each ending
follows a form Tolkien wrote, but a turn of phrase may be at fault.

## The Page That Plays the Reading

The page is this repo's site on GitHub Pages, GitHub's service that
serves the files a repo's workflow uploads as a website, at
<https://nottoseethesun.github.io/import-into-bitcoin-knots-from-seed-phrase/>.
The reading has a page of its own because GitHub's page for an audio
file kept in a repo has no player: it hands the file over as a download.

The Quenya, its reading and the page were made with
[tolkien-language-and-speech-tools](https://github.com/nottoseethesun/tolkien-language-and-speech-tools),
the owner's repo of tools for Tolkien's languages, whose docs give the
method of the translation and the steps of a reading. Nothing in this
repo runs those tools or needs them: they are run from a clone of their
repo, on this folder's files, and what they write is kept in
`pages-site/`, at this repo's top folder.

## The Files

| File | What it holds |
| ---- | ------------- |
| `caption.gloss.json` | The caption's sentences in Quenya, in order, each with a literal reading in English and the part of the English caption it renders. What stands in round brackets is a name kept as it is written elsewhere, which the reading leaves out. |
| `caption.words.json` | The record of every word of those sentences: its dictionary form in Eldamo, a lexicon of Tolkien's languages; Eldamo's mark for how far the word is attested; the ending it carries; a source; and a note where the word stands for another of the English. |
| `caption.names.json` | The sounds of the one name not spelt by Quenya's rules, Tolkien. |
| `caption.reading.json` | The figures of the reading: its pace, its pauses and its loudness. |
| `caption.page.json` | The words of the page that are not the caption's: its heading, which is the words of the README's link; its introduction; the note on the voice and the voice's credit; the words that introduce the Quenya; and the reading's file name. |

`pages-site/` holds what the tools wrote from them: `index.html`, the
page, and `readme-banner-caption_quenya-language.mp3`, the reading.

## Changing the Caption

The caption's words are written in three places that must agree: the
README, `caption.gloss.json` and the page. This repo has no tests, so
nothing checks the three against each other: a change is made in this
order, and none of the three is changed alone.

1. The sentences of `caption.gloss.json` are changed, and the record in
   `caption.words.json` with them, by the method the tools' docs give.
2. The README's picture, whose alt text holds the caption in both
   languages, and the two paragraphs beneath it are given the new words.
3. The reading and the page are made again, by the two commands below,
   run from the top folder of a clone of the tools' repo that stands
   beside this repo.

```bash
npm run spoken-reading -- --language quenya --figures ../import-into-bitcoin-knots-from-seed-phrase/assets/readme-banner-caption/caption.reading.json --gloss ../import-into-bitcoin-knots-from-seed-phrase/assets/readme-banner-caption/caption.gloss.json --exceptions ../import-into-bitcoin-knots-from-seed-phrase/assets/readme-banner-caption/caption.names.json --out ../import-into-bitcoin-knots-from-seed-phrase/pages-site/readme-banner-caption_quenya-language.mp3
npm run listening-page -- --language quenya --page ../import-into-bitcoin-knots-from-seed-phrase/assets/readme-banner-caption/caption.page.json --gloss ../import-into-bitcoin-knots-from-seed-phrase/assets/readme-banner-caption/caption.gloss.json --reading ../import-into-bitcoin-knots-from-seed-phrase/pages-site/readme-banner-caption_quenya-language.mp3 --out ../import-into-bitcoin-knots-from-seed-phrase/pages-site
```

The first command speaks the gloss's sentences with a neural voice, a
model trained on recordings of a person, and writes the reading. It needs
the voice and the outside programs that the tools' README names. The
second writes the page, with the caption's words in it, beside the
reading. Neither file of `pages-site/` is changed by hand.

## Publishing the Page

`pages.yml`, a workflow of GitHub Actions in `.github/workflows/`,
publishes the page on every push to `main`, and when it is run by hand.
Its first job uploads `pages-site/` as the repo keeps it, and its second
deploys that upload to GitHub Pages. It builds nothing. Two settings of
the repo on GitHub go with it: Pages takes its site from a workflow, and
the environment the deploy runs in, `github-pages`, takes a deploy from
`main` alone.
