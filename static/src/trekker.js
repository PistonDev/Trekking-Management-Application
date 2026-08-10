const app = Vue.createApp({

    delimiters: ['[[', ']]'],

    data(){
        return{
            sidebarOpen: false,
            activeMenu: "dashboard",

            myBookings: 0,
            myBookings_info: [],
            booked_ids: [],

            treks: [],
            booked_treks: [],
            history_treks: [],

            profile: {
                name: "",
                email: "",
                contact: ""
            }
        }
    },

    mounted(){
        fetch('/trekker/data')
        .then(res => res.json())
        .then(data => {
            this.myBookings = data.myBookings
            this.myBookings_info = data.myBookings_info
            this.booked_ids = data.booked_trek_ids

            this.treks = data.available_treks
            this.booked_treks = data.booked_treks
            this.history_treks = data.history_treks

            this.profile = data.profile
        });
    },

    methods: {

        toggleSideBar(){
            this.sidebarOpen = !this.sidebarOpen;
        },

        setMenu(menu){
            this.activeMenu = menu;
        },

        bookTrek(TID){
            fetch('/trekker/book', {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    TID: TID
                })
            })
            .then(res => res.json())
            .then(data => {
                if (data.success === true){
                    this.booked_ids.push(TID)
                    alert("trek booked successfully!")

                    window.location.href = `/trekker`
                }
                else{
                    alert("failed to book the trek!")
                }
            })
        },

        cancelTrek(TID){
            fetch('/trekker/unbook',{
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    TID: TID
                })
            })
            .then(res => res.json())
            .then(data =>{
                if (data.success === true){
                    this.booked_ids = this.booked_ids.filter(id => id !== TID)
                    alert("trek cancelled successfully!")

                    window.location.href = `/trekker`
                }
                else{
                    alert("failed to unbook the trek!")
                }
            })
        },

        updateProfile(){
            fetch('/trekker/profile', {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    profile: this.profile
                })
            })
            .then(res => res.json())
            .then(data => {
                if (data.success === true){
                    alert("profile changed successfully!")
                    this.profile = data.profile
                }
                else{
                    alert("failed to change the profile!")
                }
            })
        }
    }

})

app.mount("#app")