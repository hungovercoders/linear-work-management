# Slides

<div class="lwm-lead" markdown>
The guide as a talk you can give in an hour. It puts questions to the room, has one exercise,
and takes its facts from these pages, so it says what they say.
</div>

[Open the slides](https://hungovercoders.github.io/linear-work-management/slides/deck.html){ .md-button .md-button--primary }

## Giving the talk

The talk is 19 slides in 45 minutes, which leaves 15 for questions. Four of the 19 are a
single question for the room, and one is an exercise where people sort six requests into
project work or a kind of BAU. The first slide shows the six parts and how long each takes.
After the Questions slide there are nine spare slides, for a question that needs one.

Move
:   Right and left arrows, or click. Most slides build one piece at a time, so the room listens
    to you and doesn't read ahead. Press `A` to show a whole slide at once. The address changes
    with each slide, so you can link to one.

Notes
:   Press `N` for a line on what to say for each slide.

Timer
:   Press `T` when you start. The footer then shows the minutes gone, and the minute you should
    finish the current slide by. It turns red when you're behind.

Handout
:   Print from the browser for one slide to a page, with the notes underneath.

## How it stays in step

Nothing on a slide is a second copy of a fact. When the site is built, each slide takes what
it shows from one of three places:

A section of a guide page
:   The cards, lists and strips you see on the site.

The model file
:   Numbers such as the vulnerability deadlines, read from [`model.yml`](model.yml).

A diagram
:   The same drawing the page uses.

The slide titles, the questions, the six requests in the exercise and the presenter's notes
are written for the talk. Those, the running order and the timings are in
[`slides.yml`](https://github.com/hungovercoders/linear-work-management/blob/main/docs/slides.yml).
If anything a slide names is renamed or removed, or the talk runs past 45 minutes, the build
fails and says which slide to fix. An exercise answer that isn't a kind of BAU in the model file
fails it too.
