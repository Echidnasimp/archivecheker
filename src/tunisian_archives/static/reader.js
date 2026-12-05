"use strict";
document.querySelectorAll("img[data-unavailable]").forEach((image) => {
  const unavailable = () => {
    image.hidden = true;
    const notice = document.getElementById(image.dataset.unavailable);
    if (notice) notice.hidden = false;
  };
  image.addEventListener("error", unavailable);
  if (image.complete && image.naturalWidth === 0) unavailable();
});
