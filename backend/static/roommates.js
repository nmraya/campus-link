startListings({
    endpoint: "/api/roommates",
    createHeading: "Create a roommate listing",
    fileds: [
        "title",
        "listing_type",
        "location",
        "rent",
        "description"
    ],
    title: item => item.title,
    details: item => [
        item.listing_type,
        `Location: ${item.location}`,
        `Monthly rent / budget: $${item.rent.toLocaleString("en-US")}`
    ]
});