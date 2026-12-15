# AccessProof · Narration

## 01 / A question for the next shift
A chair appears near the library ramp after a campus event.
Was it there yesterday, just outside the photograph?
That small uncertainty can send a facilities team back across campus.
AccessProof helps the next person repeat the inspection.

## 02 / The public walkthrough
This is our public website. The ramp is an illustration.
Start with the reference. Notice the doorway and the two rails.
Select Chair. The box marks something a person should check.
Select Low light. The new instruction is to take another picture.
The website shows the choices. The Android phone runs the detector.

## 03 / Set a checkpoint
On the first visit, an operator names the checkpoint and takes a reference photo.
They tap corners around the part of the approach that matters.
The outline tells the next shift where to look.
It cannot tell us how much space a wheelchair needs.

## 04 / Return to the same view
On a return visit, the saved view appears over the camera preview.
Line up the doorway, check the rails and confirm the marked area.
The operator decides whether the views match.
Two steady pictures can still show different stretches of pavement.

## 05 / Decide when to retake
The phone checks brightness, sharpness and movement.
If the view is too dark, adding light is more useful than an empty result.
If the phone moves during a scan, the operator realigns and starts again.
These checks need testing in real lighting.

## 06 / What runs offline
The phone carries its own compact vision model.
It looks for two kinds of objects, chairs and bicycles.
Only one model call runs at a time.
The app spaces the selected camera frames at least a hundred and eighty milliseconds apart.
That interval is a scheduling rule, not a measured response time.

## 07 / One picture for review
A scan uses five suitable views.
The app groups repeated sightings of the same kind of object.
It keeps the picture with the most candidates in the marked area.
A brief sighting in another frame can be lost.

## 08 / The human decision
Now the operator checks the picture.
A chair might be beside the ramp, even if its box overlaps the outline.
And a carton could matter even though the model ignores it.
The operator can correct a suggestion or write a manual note.

## 09 / Keep the record
The phone saves the photos, time and review on the device.
The original machine observation stays separate from the human decision.
A later shift can reopen the visit and compare it with the reference.
This part works without an account.

## 10 / Share only by choice
For a team review, the operator chooses a workspace and signs in.
They explicitly approve sharing both images and the record.
An interrupted upload stays incomplete.
The original account can retry without creating another visit.

## 11 / What we tested
We tested the live review service with two accounts and two synthetic images.
An uninvited user could not retrieve the evidence.
After an owner granted access, both images opened for the new member.
A separate Android emulator test exercised the offline journey.

## 12 / What we still need to learn
The next step is a physical phone trial.
We propose eighty clips across eight checkpoints.
Can an independent reviewer judge the same area more often than with ordinary photos?
We also need to measure retakes, review time, heat and battery use.

## 13 / Try the example
Try all three views on the website.
The project repository includes the design, test records and study plan.
AccessProof helps people compare evidence.
A person still has to check the route.
