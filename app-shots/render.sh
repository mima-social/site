#!/bin/sh
# Render the dummy app pages to the screenshots the site uses.
#   python3 app-shots/build.py && sh app-shots/render.sh
#   sh app-shots/render.sh agent-button sort-menu   # only these pictures
# Needs Google Chrome and cwebp (brew install webp). Output: site-assets/app/<view>.webp
# and its sidecar <view>.webp.json, which records the Mima release the view was
# matched against (app-shots/provenance.py).
set -e
cd "$(dirname "$0")/.."
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
PORT="${PORT:-8799}"
W="${W:-800}"
H="${H:-540}"
mkdir -p site-assets/app
# Pictures to render: the names given, or all of them.
ONLY=" $* "
want() {
  [ "$ONLY" = "  " ] && return 0
  case "$ONLY" in *" $1 "*) return 0 ;; esac
  return 1
}
# Write a picture's sidecar: stamp <file in site-assets/app> <view>
stamp() { python3 app-shots/provenance.py "$1" "$2"; }
python3 -m http.server "$PORT" >/dev/null 2>&1 &
SERVER=$!
trap 'kill $SERVER' EXIT
sleep 1
# agent-chat (the site's MCP section) and agent-people (the hero tour's fourth
# tab) are the generic AI chat window, not Mima views.
for view in feed board compose conversations thread summary agent-chat agent-people; do
  want "$view" || continue
  VW="$W"; VH="$H"
  [ "$view" = summary ] && VH=660
  # The hero tour's pictures and the scroller's frame share one size.
  # board, compose and conversations draw a 1104px window into it (html.wide
  # in app.css), so the Board has three columns.
  { [ "$view" = board ] || [ "$view" = compose ] || [ "$view" = conversations ] || [ "$view" = feed ] || [ "$view" = agent-people ]; } && VW=960 && VH=648
  # The agent section's chat: a narrower, shorter canvas, so its text is larger
  # on the page and the finished answer fills the window.
  [ "$view" = agent-chat ] && VW=780 && VH=600
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
    --virtual-time-budget=4000 --window-size="$VW,$VH" \
    --screenshot="site-assets/app/$view.png" "http://localhost:$PORT/app-shots/$view.html" 2>/dev/null
  cwebp -quiet -q 88 "site-assets/app/$view.png" -o "site-assets/app/$view.webp"
  stamp "$view.webp" "$view"
  MV="$view"; [ "$view" = compose ] && MV=compose-typed
  # Phone frame: the same page rendered at a narrow window, so the UI reflows
  # and stays legible at 390px.
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
    --virtual-time-budget=4000 --window-size=600,520 \
    --screenshot="site-assets/app/$view-m.png" "http://localhost:$PORT/app-shots/phone.html#$MV" 2>/dev/null
  cwebp -quiet -q 88 -crop 0 0 780 1040 "site-assets/app/$view-m.png" -o "site-assets/app/$view-m.webp"
  stamp "$view-m.webp" "$MV"
  rm "site-assets/app/$view-m.png"
  rm "site-assets/app/$view.png"
  echo "rendered site-assets/app/$view.webp"
done
# Summary dialog close-up (site AI section).
if want summary-card; then
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
  --virtual-time-budget=4000 --window-size=720,542 \
  --screenshot="site-assets/app/summary-card.png" "http://localhost:$PORT/app-shots/summary-card.html" 2>/dev/null
cwebp -quiet -q 88 "site-assets/app/summary-card.png" -o "site-assets/app/summary-card.webp"
rm "site-assets/app/summary-card.png"
stamp summary-card.webp summary-card
echo "rendered site-assets/app/summary-card.webp"
fi
# Tall timeline strip, scrolled inside a window frame on the site. Its height is
# the strip's own (11 posts and 12px above and below): if the posts change,
# measure the page again and change it here and in launch.css (@keyframes timeline).
if want timeline-strip; then
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
  --virtual-time-budget=4000 --window-size=960,3949 \
  --screenshot="site-assets/app/timeline-strip.png" "http://localhost:$PORT/app-shots/timeline-strip.html" 2>/dev/null
cwebp -quiet -q 84 "site-assets/app/timeline-strip.png" -o "site-assets/app/timeline-strip.webp"
rm "site-assets/app/timeline-strip.png"
stamp timeline-strip.webp timeline-strip
echo "rendered site-assets/app/timeline-strip.webp"
fi
# Learn guide views: the cross-posting, inbox, AI agents and lists guides.
# provenance.py records which release each was matched to. accounts-card and
# post-status are as tall as their content: change the height if it changes.
for spec in "inbox-summary 960 648" "accounts-card 720 800" "post-status 960 890" "sort-menu 960 420" "omni-reply 960 648" "delete-crosspost 960 720" "compose-typed 960 648" "connectors-card 720 928" "agent-button 960 360" "lists-rail 1280 800"; do
  set -- $spec
  OUT="$1"; [ "$1" = compose-typed ] && OUT=compose-typed-desk
  want "$OUT" || continue
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
    --virtual-time-budget=4000 --window-size="$2,$3" \
    --screenshot="site-assets/app/$OUT.png" "http://localhost:$PORT/app-shots/$1.html" 2>/dev/null
  # The composer shot keeps only the bottom of the window, so the composer reads.
  CROP=""; [ "$OUT" = compose-typed-desk ] && CROP="-crop 0 720 1920 576"
  cwebp -quiet -q 88 $CROP "site-assets/app/$OUT.png" -o "site-assets/app/$OUT.webp"
  rm "site-assets/app/$OUT.png"
  stamp "$OUT.webp" "$1"
  echo "rendered site-assets/app/$OUT.webp"
done
# Guides views (/guides/), matched to a release tag: onboarding's first step,
# the News Wall Timeline, the same with Saved on, and its composer.
for spec in "onboard-networks 672 640 onboard-networks" "news-wall 960 648 news-wall" "news-wall-saved 960 648 news-wall-saved" "conversations-07 960 900 composer"; do
  set -- $spec
  want "$4" || continue
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
    --virtual-time-budget=4000 --window-size="$2,$3" \
    --screenshot="site-assets/app/$4.png" "http://localhost:$PORT/app-shots/$1.html" 2>/dev/null
  # The composer shot keeps only the bottom of the window, so the composer reads.
  # Its page is Conversations (the same composer) in a taller window: the list
  # ends above the crop, so nothing shows in the band over the composer.
  CROP=""; [ "$4" = composer ] && CROP="-crop 0 1520 1920 280"
  cwebp -quiet -q 88 $CROP "site-assets/app/$4.png" -o "site-assets/app/$4.webp"
  rm "site-assets/app/$4.png"
  stamp "$4.webp" "$1"
  echo "rendered site-assets/app/$4.webp"
done
# More Guides views matched to a release tag: Conversations (the whole window,
# its list fully in view) and Settings > General (the dialog alone).
# Each height fits its content: change it if the rows or the panel change.
for spec in "conversations-07 960 866" "settings-general 720 808"; do
  set -- $spec
  want "$1" || continue
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
    --virtual-time-budget=4000 --window-size="$2,$3" \
    --screenshot="site-assets/app/$1.png" "http://localhost:$PORT/app-shots/$1.html" 2>/dev/null
  cwebp -quiet -q 88 "site-assets/app/$1.png" -o "site-assets/app/$1.webp"
  rm "site-assets/app/$1.png"
  stamp "$1.webp" "$1"
  echo "rendered site-assets/app/$1.webp"
done
# Learn views new in Mima 0.8.0: Substack on the News Wall (a Note and an
# article), Settings > Notifications (the dialog alone), your own post while
# its video uploads, and the composer with a video attached.
# Each height fits its content: change it if the posts or the panel change.
for spec in "substack-wall 960 928" "notifications-card 720 1014" "video-post 960 1002" "video-compose 960 648"; do
  set -- $spec
  want "$1" || continue
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
    --virtual-time-budget=4000 --window-size="$2,$3" \
    --screenshot="site-assets/app/$1.png" "http://localhost:$PORT/app-shots/$1.html" 2>/dev/null
  # The composer shot keeps only the bottom of the window, so the composer reads.
  CROP=""; [ "$1" = video-compose ] && CROP="-crop 0 720 1920 576"
  cwebp -quiet -q 88 $CROP "site-assets/app/$1.png" -o "site-assets/app/$1.webp"
  rm "site-assets/app/$1.png"
  stamp "$1.webp" "$1"
  echo "rendered site-assets/app/$1.webp"
done
