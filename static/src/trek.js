const app = Vue.createApp({

    delimiters: ['[[', ']]'],

    data(){
        return{
            trek: {
                name: "",
                location: "",
                duration: "",
                difficulty: "",
                slots: "",
                start_date: ""
            }
        }
    },

    methods: {
        createTrek(){
            fetch('/admin/create_trek',{
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(this.trek)
            })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    alert("trek created successfully!")
                }
                else{
                    alert("failed to create the trek")
                }
            })
            .then(() => {
                window.location.href = "/admin"
            })
        }

    }

})

app.mount("#app")