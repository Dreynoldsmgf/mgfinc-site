(function () {
  var video = document.getElementById("stwh-hero-loop");
  if (video && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    var mobile = window.matchMedia("(max-width: 700px)").matches;
    var src = mobile
      ? "/small-town-wild-history/assets/hero-loop.mp4"
      : "/small-town-wild-history/assets/hero-loop-wide.mp4";
    var poster = mobile
      ? "/small-town-wild-history/assets/hero-loop-poster.jpg"
      : "/small-town-wild-history/assets/hero-loop-wide-poster.jpg";
    video.poster = poster;
    video.src = src;
    video.addEventListener("loadeddata", function () {
      video.parentElement.classList.add("has-video");
      var play = video.play();
      if (play && play.catch) play.catch(function () {});
    });
  }

  var form = document.getElementById("story-form");
  if (!form) return;
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var town = form.town.value.trim();
    var subject = "Town story: " + town + " — please include town, state, story, and a source link";
    var body =
      "Town and state: " + town + "\n" +
      "What happened: " + form.what.value.trim() + "\n" +
      "Roughly when: " + (form.when.value.trim() || "(not given)") + "\n" +
      "Source: " + (form.source.value.trim() || "(not given)") + "\n" +
      "Name: " + (form.name.value.trim() || "(not given)") + "\n" +
      "Email: " + (form.email.value.trim() || "(not given)");
    window.location.href =
      "mailto:voices@mgfinc.com?subject=" +
      encodeURIComponent(subject) +
      "&body=" +
      encodeURIComponent(body);
  });
})();
