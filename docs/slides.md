# Slides

<div class="lwm-lead" markdown>
The guide as two talks, an hour each. Both put questions to the room, have one exercise, and
take their facts from these pages, so they say what the pages say.
</div>

<div class="lwm-cards" markdown="block">

[<span class="lwm-kicker">First hour</span><b>Linear 101</b><span>For people new to Linear: what you'll see, and what to do in your first week.</span>](https://hungovercoders.github.io/linear-work-management/slides/linear-101.html){ .lwm-card .is-slate }

[<span class="lwm-kicker">Second hour</span><b>How we use Linear</b><span>For people who know the basics: the levels, the five rules, BAU, teams and agents.</span>](https://hungovercoders.github.io/linear-work-management/slides/deck.html){ .lwm-card .is-amber }

</div>

## Linear 101

Give this one first. It is 18 slides in 45 minutes, with 15 left for questions, and it works
best with Linear open beside the slides. It follows the [Linear 101](linear-101.md) page: the
eight words you need, where to look each morning, taking an issue from Todo to Done, raising
work, six keys and a first-week checklist. The exercise sorts five requests by type, and the
last slide has everyone raise a real issue before they leave. Five spare slides follow the
Questions slide.

## How we use Linear

This talk assumes the room knows the basics from the first. It is 19 slides in 45 minutes, which leaves 15 for questions. Four of the 19 are a
single question for the room, and one is an exercise where people sort six requests into
project work or a kind of BAU. The first slide shows the six parts and how long each takes.
After the Questions slide there are nine spare slides, for a question that needs one.

## Giving either talk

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

No fact is typed into a slide. When the site is built, each slide takes what
it shows from one of three places:

A section of a guide page
:   The cards, lists and strips you see on the site.

The model file
:   Numbers such as the vulnerability deadlines, read from [`model.yml`](model.yml).

A diagram
:   The same drawing the page uses.

The slide titles, the questions, the requests in each exercise and the presenter's notes
are written for the talk. Those, the running order and the timings are in
[`slides-101.yml`](https://github.com/hungovercoders/linear-work-management/blob/main/docs/slides-101.yml)
and [`slides.yml`](https://github.com/hungovercoders/linear-work-management/blob/main/docs/slides.yml).
If anything a slide names is renamed or removed, or the talk runs past 45 minutes, the build
fails and says which slide to fix. An exercise answer that isn't a type or a kind of BAU in the model file
fails it too.
