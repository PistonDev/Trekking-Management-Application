const app = Vue.createApp({

    delimiters: ['[[', ']]'],

    methods: {
        assign(UID, TID){
            fetch(`/admin/assign_trek`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    "UID": UID,
                    "TID": TID
                })
            })
            .then(res => res.json())
            .then(data => {
                if (data.success === true) {
                    alert("trek assigned successfully")
                    window.location.href = "/admin"
                }
            })
        }
    }

})

app.mount("#app")