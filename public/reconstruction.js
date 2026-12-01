for (const screen of document.querySelectorAll(".film-screen")) {
  const video = screen.querySelector("video");
  const play = screen.querySelector(".film-play");
  if (!video || !play || !video.canPlayType("video/mp4")) continue;

  function showPoster() {
    video.controls = false;
    play.hidden = false;
    screen.classList.add("shows-poster");
  }

  play.addEventListener("click", async () => {
    play.hidden = true;
    video.controls = true;
    screen.classList.remove("shows-poster");
    try {
      await video.play();
      video.focus({ preventScroll: true });
    } catch {
      // Keep the browser's native controls available for a retry.
      video.focus({ preventScroll: true });
    }
  });
  video.addEventListener("ended", () => {
    const returnFocus = document.activeElement === video;
    video.load();
    showPoster();
    if (returnFocus) play.focus({ preventScroll: true });
  });
  showPoster();
}
