# The five rules

<div class="lwm-lead" markdown>
These five are what we insist on. Most of the rest of this guide is a default you can change,
and [What's fixed and what's yours](whats-fixed.md) says which is which.
</div>

## 1. Every initiative says how it will be measured

"Make onboarding effortless" is a good ambition. It becomes an initiative when you add Key
Results: the few things that will be true if it worked.

Measured
:   A number with a start and a target. *Activation rate, 22% to 30%.*

Committed
:   Something that's either done or not. *SOC 2 Type II report issued.*

Write them before any project goes underneath, because each project has to pick one to move.

## 2. Every project says which Key Result it moves, and by how much

A project exists to move a number. So it names the Key Result and the change it expects (its
delta): "activation, 22% to 30%". Now anyone can check whether it worked.

You don't need this on day one. A project in `Idea` or `Scoping` only needs a lead and a line on
what it's exploring. The rule starts when the project becomes `Planned`.

A project is only `Completed` when the number has moved, however much has shipped.

[What happens when an idea is ready to be planned](projects.md#becoming-planned)

## 3. Every issue is in a project or has one `bau/*` label

Every issue belongs somewhere, and there are only two places.

In a project
:   This is planned work, tied to a Key Result.

One `bau/*` label, no project
:   This is business as usual. It arrived, and it's measured against the team's service levels.

Both
:   Pick one and drop the other.

Neither
:   Nobody can tell where it belongs, so it gets lost. `linear-doctor` lists these.

## 4. One named person owns each initiative and each project

When two people own something, each assumes the other has it. So it's always one person, by
name.

An initiative's owner can say why it matters and how we'll know it worked. A project's lead is
the person delivering it. Teams still own issues, and a project can use several teams. An agent can do the work, but it
can't be the owner ([working with agents](agents.md)).

## 5. Initiatives and projects have dates once they're planned

Work with no date can't be put in order, and nobody waiting on it can tell whether it will
arrive in time.

[Initiatives]({{ linear }}/initiatives) get a target date when they're agreed. Projects get a start and an end when they
become `Planned`. Ideas are exempt until then.

Next: [What's fixed and what's yours](whats-fixed.md) says what else is the same for
everyone, and the [worked example](examples.md) shows the rules on real work.
