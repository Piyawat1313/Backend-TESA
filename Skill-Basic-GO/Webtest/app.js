const baseURL = 'https://emboss-ipad-scared.ngrok-free.dev/course';

fetch(baseURL, {
    headers: { 'ngrok-skip-browser-warning': 'true' }
})
    .then(resp => resp.json())
    .then(data => {
        displayData(data);
        appendData(data);
    })
    .catch(err => console.error(err));

function displayData(data) {
    document.querySelector("pre").innerHTML = JSON.stringify(data, null, 2);
    return data;
}

function appendData(data){
    var mainContainer = document.getElementById("myData");

    if(!mainContainer){
        console.error("not found element id='Mydata' ");
        return;
    }

    if(!Array.isArray(data)){
        if(data && typeof data === 'object'){
            data = [data];
        }
        else{
            console.error("Data is not correct: ", data);
            return;
        }
    }

    for(var i = 0; i < data.length; i++){
        var div = document.createElement("div");
        div.innerHTML = 'CourseID: ' + data[i].id + ' ' + data[i].course_name + ' ' + data[i].price + ' ' + data[i].instructor;
        mainContainer.appendChild(div);
    }
}