const mainArea = document.getElementById('mainArea');

// text
const textInput = document.getElementById('textInput');
if (textInput) {
  textInput.addEventListener('input', function() {
    mainArea.innerHTML = `<h3>Text</h3><div>${this.value}</div>`;
  });
}

// header and footer
function updateHeaderFooter() {
  const header = document.getElementById('headerInput').value;
  const footer = document.getElementById('footerInput').value;
  mainArea.innerHTML = `<h3>Header & Footer</h3>
    <div><strong>Header:</strong> ${header}</div>
    <div><strong>Footer:</strong> ${footer}</div>`;
}
const headerInput = document.getElementById('headerInput');
const footerInput = document.getElementById('footerInput');
if (headerInput && footerInput) {
  headerInput.addEventListener('input', updateHeaderFooter);
  footerInput.addEventListener('input', updateHeaderFooter);
}

// fileinput
const fileInputs = [
  { id: 'imageFile', label: "Image", imgPreview: true },
  { id: 'watermarkFile', label: "Watermark", imgPreview: true },
  { id: 'backgroundFile', label: "Background", imgPreview: true },
  { id: 'buttonFile', label: "Button", imgPreview: true },
  { id: 'linkFile', label: "Link" },
  { id: 'attachFile', label: "Attach File", imgPreview: true },
  { id: 'optionFile', label: "Option" },
  { id: 'soundFile', label: "Sound", audioPreview: true },
  { id: 'videoFile', label: "Video", videoPreview: true },
];

fileInputs.forEach(opt => {
  const input = document.getElementById(opt.id);
  if (input) {
    input.addEventListener('change', function() {
      // Show the file name in the left panel
      let fileName = this.files[0] ? this.files[0].name : '';
      const fileNameSpan = document.getElementById(opt.id + 'Name');
      if (fileNameSpan) {
        fileNameSpan.textContent = fileName;
      }

      // Show selected content in the middle area
      mainArea.innerHTML = ""; // Clear previous content
      if (this.files && this.files[0]) {
        const file = this.files[0];

        // File name display
        const fileNameDiv = document.createElement('div');
        fileNameDiv.innerHTML = `<strong>${opt.label}:</strong> ${file.name}`;
        mainArea.appendChild(fileNameDiv);

        // Special handling for Attach File (PDF extract)
        if (opt.id === "attachFile" && (file.type === "application/pdf" || file.name.endsWith('.pdf'))) {
          const formData = new FormData();
          formData.append("file", file);

          fetch("/extract_pdf", {
            method: "POST",
            body: formData
          })
          .then(res => res.json())
          .then(data => {
            console.log("Extracted PDF content:", data);
            mainArea.innerHTML = ""; // clear middle panel

            /*data.pages.forEach((page, idx) => {
              const pageDiv = document.createElement("div");
              pageDiv.classList.add("page");

              const header = document.createElement("h3");
              header.textContent = `Page ${idx + 1}`;
              pageDiv.appendChild(header);

              // Editable text blocks
              page.text_blocks.forEach(block => {
                const textEl = document.createElement("div");
                textEl.contentEditable = true;
                textEl.textContent = block.text;
                textEl.classList.add("pdf-text-block");
                pageDiv.appendChild(textEl);
              });

              // Images
              page.images.forEach(img => {
                const imgEl = document.createElement("img");
                imgEl.src = "data:image/png;base64," + img.image_data;
                imgEl.style.maxWidth = "200px";
                imgEl.style.margin = "5px";
                pageDiv.appendChild(imgEl);
              });

              mainArea.appendChild(pageDiv);
            });
          })
          .catch(err => {
            console.error("Error extracting PDF:", err);
            alert("Error extracting PDF");
          });*/

         data.pages.forEach(page => {
                const pageDiv = document.createElement("div");
                pageDiv.classList.add("pdf-page");
                pageDiv.style.position = "relative";
                pageDiv.style.width = page.width + "px";
                pageDiv.style.height = page.height + "px";
                pageDiv.style.margin = "20px auto";
                pageDiv.style.background = "#fff";
                pageDiv.style.boxShadow = "0 0 6px rgba(0,0,0,0.2)";

                // Render text blocks with exact position and style
                page.text_blocks.forEach(block => {
                  const textEl = document.createElement("div");
                  textEl.textContent = block.text;
                  textEl.contentEditable = true;
                  textEl.style.position = "absolute";
                  textEl.style.left = block.x + "px";
                  textEl.style.top = block.y + "px";
                  textEl.style.width = block.width + "px";
                  textEl.style.height = block.height + "px";
                  textEl.style.fontFamily = block.font;
                  textEl.style.fontSize = block.size + "px";
                  textEl.style.color = block.color;
                  textEl.style.whiteSpace = "pre-wrap";
                  pageDiv.appendChild(textEl);
                });

                // Render images at exact position
                page.images.forEach(img => {
                  const imgEl = document.createElement("img");
                  imgEl.src = "data:image/png;base64," + img.image_data;
                  imgEl.style.position = "absolute";
                  imgEl.style.left = img.x + "px";
                  imgEl.style.top = img.y + "px";
                  imgEl.style.width = img.width + "px";
                  imgEl.style.height = img.height + "px";
                  pageDiv.appendChild(imgEl);
                });

                mainArea.appendChild(pageDiv);
              });
            })
            .catch(err => {
              console.error("Error extracting PDF:", err);
              alert("Error extracting PDF");
            });

          return; // Skip rest of default preview for attachFile PDFs
        }

        // image preview
        if (opt.imgPreview && file.type.startsWith('image/')) {
          const img = document.createElement('img');
          img.src = URL.createObjectURL(file);
          img.style.maxWidth = "90%";
          img.style.maxHeight = "700px";
          img.alt = file.name;
          img.style.display = "block";
          img.style.margin = "16px auto";
          mainArea.appendChild(img);
        }
        // Audio preview
        else if (opt.audioPreview && file.type.startsWith('audio/')) {
          const audio = document.createElement('audio');
          audio.controls = true;
          audio.src = URL.createObjectURL(file);
          audio.style.display = 'block';
          audio.style.margin = "24px auto";
          mainArea.appendChild(audio);
        }
        // video preview
        else if (opt.videoPreview && file.type.startsWith('video/')) {
          const video = document.createElement('video');
          video.controls = true;
          video.src = URL.createObjectURL(file);
          video.style.maxWidth = "90%";
          video.style.maxHeight = "700px";
          video.style.display = "block";
          video.style.margin = "16px auto";
          mainArea.appendChild(video);
        }
        // Text files
        else if (file.type.startsWith('text/') || file.name.match(/\.(txt|csv|json|md)$/i)) {
          const reader = new FileReader();
          reader.onload = function(e) {
            const pre = document.createElement('pre');
            pre.textContent = e.target.result;
            pre.style.marginTop = "16px";
            pre.style.maxHeight = "700px";
            pre.style.overflow = "auto";
            pre.style.background = "#f3f3f3";
            pre.style.padding = "10px";
            pre.style.borderRadius = "4px";
            pre.style.width = "95%";
            mainArea.appendChild(pre);
          }
          reader.readAsText(file);
        }
        // To fill the middlespace by pdf
        else if (file.type === "application/pdf" || file.name.endsWith('.pdf')) {
          const object = document.createElement('object');
          object.type = 'application/pdf';
          object.data = URL.createObjectURL(file);
          object.width = "100%";
          object.height = "850px";
          object.style.minHeight = "600px";
          object.innerHTML = `
            <p>PDF preview not supported. 
              <a href='${URL.createObjectURL(file)}' target='_blank'>Download PDF</a>.
            </p>`;
          mainArea.appendChild(object);
        }
        // Other file types: Show download link
        else {
          const note = document.createElement('div');
          note.innerHTML = `Cannot preview this file type. <a href="${URL.createObjectURL(file)}" download="${file.name}">Download file</a>`;
          note.style.marginTop = "16px";
          note.style.color = "#888";
          mainArea.appendChild(note);
        }
      }
    });
  }
});

// document.querySelectorAll('.page-thumbnail').forEach(function(thumbnail) {
//   thumbnail.addEventListener('click', function() {
//     const pageNum = thumbnail.getAttribute('data-page');
//     const pageSrc = thumbnail.getAttribute('data-src');
//     mainArea.innerHTML = `<h2>Page ${pageNum}</h2>
//       <img src="${pageSrc}" style="max-width:99%; box-shadow:0 0 12px #bbb; margin:18px 0;">`;
//   });
// });
