---
title: When a Cutoff Changes a Digit Count
summary: Build four-digit multiples of five from six digits without repeating any.
  Then see whether sliding both ends of the counting window changes the total.
topics:
- AMC 8
- Counting
- Place value
sources:
- title: AMC Registration + Information
  url: https://maa.org/amcreg/
  publisher: Mathematical Association of America
- title: American Mathematics Competitions
  url: https://maa.org/student-programs/amc/
  publisher: Mathematical Association of America
- title: Make an Ordered List
  url: https://connect.maa.org/viewdocument/make-an-ordered-list?CommunityKey=23b1e210-33fb-4cc6-b294-019eb20eba58&tab=librarydocuments
  publisher: Mathematical Association of America
id: 2026-11-27-2133
slug: when-a-cutoff-changes-a-digit-count
date: '2026-11-27'
timestamp: '2026-11-27T21:33:24-05:00'
model: gpt-6.2-sol
word_count: 544
---

Suppose a counting problem asks for numbers smaller than 5,000. You can settle that condition as soon as you know the thousands digit. Change the cutoff to 4,500 and the thousands digit sometimes leaves you with a second decision. The problem below uses two cutoffs, plus digit rules that can make one part of the range much more crowded than another.

## The challenge

**Original practice · AMC 8**

You have six cards labeled 0, 1, 2, 3, 4, and 5. Choose four different cards and arrange them to make a four-digit whole number. How many different numbers you can make this way are divisible by 5 and strictly between 2,500 and 4,500?

## What a good list lets you check

Imagine you are checking a friend's count. They have written down a page of numbers, and every entry you inspect follows the rules. That tells you the numbers you looked at belong on the list. It still leaves a harder question. How can you tell whether anything is missing? An ordered list, a list arranged by a rule you can follow, gives you a way to check gaps as well as entries.

Take a different example. Suppose you are putting two scoops of ice cream in a cone and can choose vanilla, chocolate, or strawberry for each scoop. The same flavor is allowed twice, and the scoop on top matters. You can group the cones by the top flavor and go through the bottom flavors in the same order in each group. If you decide that the scoops must be different, you can use the same list and cross out one cone in each group. Every group loses exactly one for the same reason. If the shop instead runs out of chocolate just as it starts putting on the bottom scoops, the consequences depend on which restrictions you are using. Under the different-flavor rule, a cone with chocolate already on top loses no options for its bottom scoop. A list makes it possible to point to what changed.

This is a useful distinction to practice for the AMC 8, which the Mathematical Association of America (MAA) describes as covering counting and probability among other middle school topics. The MAA currently lists January 21–27, 2027, for the next contest. Its Math Club Resource Hub includes an AMC 8 practice set on making an ordered list, with a separate solutions attachment you can use to check your work afterward. [AMC contest overview](https://maa.org/student-programs/amc/) · [Registration calendar](https://maa.org/amcreg/) · [Ordered-list practice set](https://connect.maa.org/viewdocument/make-an-ordered-list?CommunityKey=23b1e210-33fb-4cc6-b294-019eb20eba58&tab=librarydocuments)

## Slide the window

After you have a count, keep the cards and the divisibility rule the same, but move the cutoffs down to 2,400 and 4,400. The number must still be strictly between the cutoffs. Does the new window contain more qualifying numbers, fewer, or the same number? By how much?

Both ends moved by 100, so the width of the window stayed the same. If your first count is organized in a way you can read back, see how much of it you can reuse. When you compare the two windows, try writing a reason beside every group whose count changes. That gives you something specific to revisit if you come back to the problem the next day and get a different total.
