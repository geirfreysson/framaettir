# The prompts behind "A viking, a warlord-poet, a fire priest and my wife"

These are the prompts I typed into Claude Code to make
[the blog post](https://www.geirfreysson.com/posts/2026-12-23-where-my-ancestors-were-born/)
and [the map](https://geirfreysson.github.io/framaettir/), between 23 and 31 December 2026.

They are in my own words, typos and all. I left out small fixes, questions about progress and
"commit and publish". Links to people's pages are replaced with `[link]`, and other changes are in
[square brackets].

![Dot chart of 97 prompts by day, 23 to 31 December 2026. More than half were typed on 30 December, the day the post was published.](prompts-over-time.svg)

## 1. Collecting the data

> i log in to this site to see this page: [link to my family tree]
>
> each element in the tree is a forefather or foremother of mine. i want to create a file with the names of them all and where they were born (you clickon them to see where they were born). can you help me do this?

> can you not open your own chrome browser that you can control and i log in with my credentials and then you take over

> can you append to the csv as you go along? so i can start y reserach even if ou haven't crawlled everything? also in the csv we should put what generation removed the person is you parse

> i don´t want to torture the server, should we have some sort of delay when we fetch?

> can you create a skill file on how to run this?

**Result:** a script that opens a browser for me to log in, then reads one page at a time with a pause in between, and a spreadsheet of ancestors with birthplace and generation.

## 2. The birthplace map

> i want you to read @forfedur.csv and create a map of iceland where we have a heatmap of where in the country geographically the first 6 generations are born

> it says "app is not following the usage policy of openstreetmap" can´t we just overlay the map on some standard map of iceland, not openstreetmap? i only want the shape of the country really and maybe some placenames

> the iformation here is perfect and so is the map, could you make the design a bit better? and then commit to a repo, push to user geirfreysson and make it appear as a static page hosted by git so that people can click on it etc and examine

> can you put the birthdate of the forfathers as 50s 60s etc instead of the exact year?

Later I tried adding more generations, and questioned the numbers:

> the map says 978 ancestors, 267 on the map, 190 [birthplaces]. does that make sense? only 25% on the map?

> in that case i only want to show 6 generations on both maps

**Result:** a heatmap drawn on a plain outline of Iceland. The further back you go, the fewer people have a recorded birthplace, so fewer generations made a better map.

## 3. Geirmundur's descendants

> i want you to login now and look at [link to Geirmundur "Hell-skin"]
>
> i want you to trace his children for about 10 generations and add to a new file, similar to @forfedur.csv where we trace where they were born, go carefully so we don't overwhelm their server

> you can look at the description of the people, sometimes it says something about geogrphy there

> can you go more generations down, all the way to 1300

> go to 1500

> i want to map the descendents of Geirmundur at some stage ... will that be successful? at what generation does it become meaning ful?

> can you create an animation showing how Geirmundur ansestors spread across the country

> for people who are born in the last 30 years i want a label with their name next to their dot ... also i want something to denote Sturlungar in the Sturlungaöld so we can see them on the map specifically

> can you add a checkbox that when ticked only shows Sturlungar and their direct anscestors and descendents

> remove the other checkboxes, i.e. lines, keep earlier generations and names (these should always be true)

**Result:** the animated map from 860 to 1500, with 346 descendants.

## 4. The timelines

> i've added a new saved file and folder [tracing my line to Snorri Sturluson] so i want the family tree to go via Snorri to myself in the visualsation rather than the current route

> in the first chapter of the blog, i want to show a progress bar in the same look as the decsendneets visualisation that shows
>
> neandrethal dies out / geirmundur arrives / geir is born
>
> mark these on a progress bar, estimate how many generations are between geirmundur and the homo sapiens dominatin

> put it at the bottom of the chapter ... also show that from geirmundur to geir is X percent of sapiens dominatino

**Result:** the line of 30 generations from Geirmundur to me, and the 40,000-year bar where those generations are the last 2.8%.

## 5. The Laki eruption

> is there a way to see on my family tree how the lakagígar eruption affected the family tree?

> is there a way to see or visualise families that were wiped out? how does one visualise that?

> do we really need 1000-1500 pages?

> thats too complicated ... i just want one chart in the blog. also could we estimate ow many people lived in iceland and put the death as a percentage? because even if deaths rise in the chart later on this could be because of more population in general (dont use islendingabok to estimate population)

> that chart ... is it precentage of my family tree? deaths in my family tree?

> in the chart for Laki, put % on the values so we know its percentages.

**Result:** one bar chart comparing the share who died each year in Iceland and among my ancestors. The more ambitious idea was dropped.

## 6. The fire priest and my wife

> now look at [a saved page] which traces mine and [my wife's] relation ... i want you also to look at this guy [link to Jón Steingrímsson, the fire priest] who is the father of the lady at the top of our mutual family tree ... i want to visualise this tree somehow, any ideas?

> can you take the Eldklerkur and draw the family tree from him to myself in the opening of that chapter? i wonder if we need to make the data for the map go back to him to tie it together

> i want that tree to be horizontal not vertical, same design as the one at the to pof the blog

> in the horizontal visualisation, could you add "wife" to the end of another line that branches out from Sigríður

> can you update the map so that it includes Sigríður Jonsdóttir the daughter of the priest

> if Sigríður is generation 7 can we show everyone from that generation on the map if we have them? and have 7th gen button to show/hide them

> how old was Jón's daughter during the eruption

**Result:** the branching timeline, and a seventh generation on the map.

## 7. Writing and editing

I wrote the text and used Claude mostly for suggestions.

> now look at the blog post and suggest a new start to "six generations back" chapter since we've added a bunch ... don't change anything just suggest

> what should i call the The fire priest of 1783 and my wife bit ... the "and my wife" sounds a bit clunky. don´t change anything only suggest. also the end is a bit abrubpt ... any ideas? and the name of the post could change now like analysing 1,000 years of family history from the vikings, to a firepriest to bla bla

> rea the blog post now and give me 1-2 sentences to end. something to tie it with linkedin but not too corny, mention the viking, fire, priest, widow and the "orphan" and how lucky i am

> read it again and fix only typos and links ... what do you think about the ending

> The Laki fissure erupted in the south of Iceland and brought with it famine and disease.
>
> i want to use the word volcano here, suggestions

> i've updated the text a bit so reread so you don't destroy anything

## 8. Design

> one thing that annoys me, example: Jón’s daughter
>
> in the text, the font doesn't have a great apostrophie so it looks a bit wonky ... is it the font or something else?

> can you try sono so i can see it on the blog

> no that does not work, switch back

> try going with your idea of using the font from the headers

> what font for headers do people use that goes well with this font? don't people often use a seperate font for headers?

> we need to do something for the text that goes with the graphs and charts, it has to be visually distinctive from the main text

> that panel thing looks great but the maps become inconsistent, they have a different background and width

**Result:** new fonts for the whole blog, and the same grey panel behind every chart and map.

## What worked for me

- **Start with the data in a simple file.** Everything else was built from one spreadsheet.
- **Say what you want to see, not how to build it.** "Horizontal, not vertical, same design as the one at the top" was enough.
- **Question the numbers.** "Does that make sense?" led to a better map.
- **Say "don't change anything, just suggest"** when you want ideas and not edits.
- **Turn things down.** Several ideas were too complicated or didn't look right, and the post is better without them.
