function deleteNote(noteId) {
  fetch("/delete-note", {
    method: "POST",
    body: JSON.stringify({ noteId: noteId }),
  }).then((_res) => {
    window.location.href = "/";
  });
}


$(document).ready(function() {
  $('#increment').on('click',function(){
      $.post('/increment',function(data){
          $('#counter').text(data.counter)
      })
  })
  $('#decrement').on('click',function(){
      $.post('/decrement',function(data){
          $('#counter').text(data.counter)
      })
  })
  $('#reset').on('click',function(){
      $.post('/reset',function(data){
          $('#counter').text(data.counter)
      })
  })
})